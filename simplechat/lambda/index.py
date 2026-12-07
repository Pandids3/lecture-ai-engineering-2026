# lambda/index.py
import json
import os
import boto3
import re  # 正規表現モジュールをインポート
from datetime import datetime, timedelta, timezone
from botocore.config import Config
from botocore.exceptions import ClientError
import urllib.error
import urllib.request


# Lambda コンテキストからリージョンを抽出する関数
#def extract_region_from_arn(arn):
    # ARN 形式: arn:aws:lambda:region:account-id:function:function-name
#    match = re.search('arn:aws:lambda:([^:]+):', arn)
#    if match:
#        return match.group(1)
#    return "us-east-1"  # デフォルト値
MODEL_ID = os.environ.get("MODEL_ID", "gemini-3.5-flash-lite")
GEMINI_API_KEY_SECRET_ARN = os.environ.get("GEMINI_API_KEY_SECRET_ARN", "")

# Se crean una sola vez por entorno de ejecución de Lambda y se reutilizan.
secrets_manager_client = None
gemini_api_key = None


def get_gemini_api_key():
    """Lee la API key desde Secrets Manager y la mantiene en memoria para reutilizarla."""
    global secrets_manager_client, gemini_api_key

    if gemini_api_key is None:
        if not GEMINI_API_KEY_SECRET_ARN:
            raise RuntimeError("GEMINI_API_KEY_SECRET_ARN is not configured")

        if secrets_manager_client is None:
            secrets_manager_client = boto3.client("secretsmanager")

        secret = secrets_manager_client.get_secret_value(
            SecretId=GEMINI_API_KEY_SECRET_ARN
        )
        gemini_api_key = secret["SecretString"]

    return gemini_api_key

# グローバル変数としてクライアントを初期化（初期値）
bedrock_client = None
bedrock_region = None

# モデルID
MODEL_ID = os.environ.get("MODEL_ID", "us.amazon.nova-lite-v1:0")

# ------------------------------------------------------------
# 共有の Bedrock への切り替え
# 第 7 回の授業のための一時的な仕組み。最終課題などでは利用不可。
# 共有のロールは宿題提出期限のあとに消える。
#
# 自分のアカウントで Bedrock がまだ使えない（アカウントの確認中、または 1 日の
# トークン数の枠が 0）ときだけ、運営のアカウントにある共有のロールを引き受けて、
# そちらの Bedrock を呼ぶ。使えるのは Amazon Nova のモデルだけ。
# ------------------------------------------------------------
SHARED_BEDROCK_ROLE_ARN = os.environ.get("SHARED_BEDROCK_ROLE_ARN", "")
use_shared_bedrock = False   # 一度切り替えたら、この Lambda が動いている間は共有のほうを使う
shared_bedrock_client = None
shared_bedrock_expiration = None


def cannot_use_own_bedrock(error):
    # 自分のアカウントの Bedrock が使えないことを表すエラーかどうか
    if not isinstance(error, ClientError):
        return False
    code = error.response.get("Error", {}).get("Code", "")
    message = error.response.get("Error", {}).get("Message", "")
    return ((code == "AccessDeniedException" and "being verified" in message)
            or (code == "ThrottlingException" and "tokens per day" in message))


def get_shared_bedrock_client():
    # 共有のロールを引き受け、その一時的な認証情報で Bedrock のクライアントを作る。
    # 認証情報は 1 時間で切れるので、残りが 5 分を切ったら作り直す
    global shared_bedrock_client, shared_bedrock_expiration
    now = datetime.now(timezone.utc)
    if shared_bedrock_client is None or shared_bedrock_expiration - now < timedelta(minutes=5):
        sts = boto3.client('sts', region_name=bedrock_region)
        credentials = sts.assume_role(
            RoleArn=SHARED_BEDROCK_ROLE_ARN,
            RoleSessionName="simplechat-shared-bedrock"
        )["Credentials"]
        shared_bedrock_client = boto3.client(
            'bedrock-runtime',
            region_name=bedrock_region,
            aws_access_key_id=credentials["AccessKeyId"],
            aws_secret_access_key=credentials["SecretAccessKey"],
            aws_session_token=credentials["SessionToken"]
        )
        shared_bedrock_expiration = credentials["Expiration"]
    return shared_bedrock_client


def invoke_bedrock(**kwargs):
    # まず自分のアカウントの Bedrock を呼び、使えないときだけ共有のほうに切り替える
    global use_shared_bedrock
    if not use_shared_bedrock:
        try:
            return bedrock_client.invoke_model(**kwargs)
        except ClientError as error:
            if not SHARED_BEDROCK_ROLE_ARN or not cannot_use_own_bedrock(error):
                raise
            print("This account cannot use Bedrock yet:", error.response["Error"]["Code"])
            print("Switching to the shared Bedrock role (temporary, for lecture 7):", SHARED_BEDROCK_ROLE_ARN)
            use_shared_bedrock = True
    return get_shared_bedrock_client().invoke_model(**kwargs)

# 1 回のリクエストで受け付ける量の上限（Bedrock の料金が増えすぎないようにする）
MAX_MESSAGE_CHARS = 4000     # 1 つのメッセージの文字数
MAX_HISTORY_MESSAGES = 20    # モデルに送る会話の履歴の数（古いものから捨てる）

# 画面に返す HTTP ヘッダー（CORS）
RESPONSE_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
    "Access-Control-Allow-Methods": "OPTIONS,POST"
}


# リクエストの内容に誤りがあるときに使う例外（400 を返す）
class BadRequest(Exception):
    pass


def make_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": RESPONSE_HEADERS,
        "body": json.dumps(body)
    }


# リクエストボディを確かめ、メッセージと会話履歴を取り出す
def parse_request(event):
    try:
        body = json.loads(event.get('body') or '')
    except json.JSONDecodeError:
        raise BadRequest("request body must be JSON")
    if not isinstance(body, dict):
        raise BadRequest("request body must be a JSON object")

    message = body.get('message')
    if not isinstance(message, str) or not message.strip():
        raise BadRequest("message must be a non-empty string")
    if len(message) > MAX_MESSAGE_CHARS:
        raise BadRequest(f"message must be at most {MAX_MESSAGE_CHARS} characters")

    conversation_history = body.get('conversationHistory', [])
    if not isinstance(conversation_history, list):
        raise BadRequest("conversationHistory must be a list")
    for msg in conversation_history:
        if (not isinstance(msg, dict)
                or msg.get("role") not in ("user", "assistant")
                or not isinstance(msg.get("content"), str)
                or len(msg["content"]) > MAX_MESSAGE_CHARS):
            raise BadRequest("conversationHistory has an invalid message")

    # 新しいほうから MAX_HISTORY_MESSAGES 件だけ使う。
    # 会話はユーザーの発言から始める必要があるので、先頭の assistant は捨てる
    history = conversation_history[-MAX_HISTORY_MESSAGES:]
    while history and history[0]["role"] != "user":
        history = history[1:]

    return message, history


def lambda_handler(event, context):
    try:
        message, conversation_history = parse_request(event)

        print("Processing message:", message)
        print("Using model:", MODEL_ID)

        # El historial interno sigue usando "assistant", como espera la aplicación.
        messages = conversation_history.copy()
        messages.append({
            "role": "user",
            "content": message
        })

        # Gemini representa los mensajes del asistente con el rol "model".
        gemini_contents = []
        for msg in messages:
            role = "model" if msg["role"] == "assistant" else "user"
            gemini_contents.append({
                "role": role,
                "parts": [{"text": msg["content"]}]
            })

        request_payload = {
            "contents": gemini_contents,
            "generationConfig": {
                "maxOutputTokens": 512,
                "temperature": 0.7,
                "topP": 0.9
            }
        }

        url = (
            "https://generativelanguage.googleapis.com/v1beta/"
            f"models/{MODEL_ID}:generateContent"
        )

        request = urllib.request.Request(
            url,
            data=json.dumps(request_payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": get_gemini_api_key()
            },
            method="POST"
        )

        # El timeout de 25 segundos queda por debajo del límite de Lambda/API Gateway.
        with urllib.request.urlopen(request, timeout=25) as response:
            response_body = json.loads(response.read().decode("utf-8"))

        candidates = response_body.get("candidates", [])
        if not candidates:
            raise RuntimeError("Gemini returned no candidates")

        candidate = candidates[0]
        parts = candidate.get("content", {}).get("parts", [])
        assistant_response = "".join(
            part.get("text", "")
            for part in parts
            if isinstance(part, dict)
        )

        if not assistant_response:
            raise RuntimeError("Gemini returned no text")

        # Registramos respuesta y uso, sin escribir la API key en los logs.
        print("Gemini response:", json.dumps({
            "text": assistant_response,
            "finishReason": candidate.get("finishReason"),
            "usageMetadata": response_body.get("usageMetadata", {})
        }, ensure_ascii=False))

        # La aplicación sigue recibiendo "assistant" en su historial.
        messages.append({
            "role": "assistant",
            "content": assistant_response
        })

        return make_response(200, {
            "success": True,
            "response": assistant_response,
            "conversationHistory": messages
        })

    except BadRequest as error:
        print("Bad request:", str(error))
        return make_response(400, {
            "success": False,
            "error": str(error)
        })

    except urllib.error.HTTPError as error:
        # Aquí aparecen, por ejemplo, errores HTTP 401, 403 o 429 de Gemini.
        error_body = error.read().decode("utf-8", errors="replace")
        print("Gemini HTTP error:", error.code, error_body)
        return make_response(500, {
            "success": False,
            "error": "Internal server error"
        })

    except Exception as error:
        # El detalle va a CloudWatch; al usuario solo se le devuelve un error genérico.
        print("Error:", str(error))
        return make_response(500, {
            "success": False,
            "error": "Internal server error"
        })