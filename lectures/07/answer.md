# Lecture 7 — Deployment and Scaling

## Basic exercise — Deploy the chat application

I deployed the `simplechat` application to AWS using Terraform. The deployment included the frontend, authentication, API, Lambda function, and logging resources.

The application opened in the browser. I changed the temporary password and confirmed that the chatbot worked.

## Implementation exercise — Limit the response length

I changed the Lambda's maximum output from 512 tokens to 64 tokens.

Terraform planned one in-place Lambda update:

```text
Plan: 0 to add, 1 to change, 0 to destroy.
```

After applying the change, CloudWatch Logs showed:

- Output tokens: 64
- Stop reason: `max_tokens`

The response was cut off because it reached the configured limit. I restored the limit to 512 tokens and applied the change. A later response ended with `end_turn`, confirming that it could finish.

This showed how the output token limit affects response length and how Terraform can update a Lambda function without replacing it.

## Extension 1 — Call Gemini from the Lambda function

I changed the chat application to use Google's Gemini API instead of Amazon Bedrock.

### Configuration and secret

The model is configured in `terraform.tfvars`:

```hcl
model_id = "gemini-3.5-flash-lite"
```

I stored the Gemini API key in AWS Secrets Manager. The key is not included in the source code or passed as a Lambda environment variable. Terraform looks up the secret's ARN and provides that ARN to the Lambda through `GEMINI_API_KEY_SECRET_ARN`.

The Lambda execution role has permission to call `secretsmanager:GetSecretValue` on that specific secret. The previous Bedrock invocation and shared-role permissions were removed from the role's policy.

### Request flow

1. API Gateway sends the chat request to the Lambda function.
2. The Lambda retrieves the API key from Secrets Manager. It caches the key in memory for reuse by later requests handled by the same Lambda runtime environment.
3. The Lambda converts the conversation history to Gemini's format: user messages use the `user` role, and assistant messages use the `model` role.
4. The Lambda sends the request to Gemini's `generateContent` endpoint.
5. The Lambda returns the generated text in the format expected by the existing frontend.

The application continues to store assistant messages internally with the `assistant` role. The conversion to `model` is only needed when building the request for Gemini.

### Verification

I first tested the Gemini API directly and received a successful response. After applying the Terraform changes, I sent a message through the deployed chatbot and confirmed the response in CloudWatch Logs.

The Gemini log showed:

- Finish reason: `STOP`
- Prompt tokens: 310
- Candidate tokens: 134
- Total tokens: 444

This confirmed that the Lambda retrieved the secret, called Gemini, and received a complete response.

## Cost notes

The class notes estimate **US$4.80 per month** for Nova Lite at 20,000 questions, assuming 40 million input tokens and 10 million output tokens in total. This is an inference cost estimate only; it excludes AWS infrastructure and other services. Actual charges depend on token usage and the prices in effect when the service is used.

The earlier CloudWatch example (9 input tokens and 91 output tokens) was one short request, not the class estimate's per-question assumption. Multiplying that single example by 20,000 would produce a different, much lower estimate and would not represent the assumptions used in the class notes.

The Gemini test confirmed that the application works with the external API. Gemini charges depend on the account's current pricing and usage.


