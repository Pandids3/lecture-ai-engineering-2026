# Lecture 9: Basic and Implementation

## Environment and method

The experiment used [open-quri](https://github.com/Pandids3/open-quri) in GitHub Codespaces, Gemini model `gemini-3.5-flash-lite`, and the distributed `aie-index-gemini.zip`. The application started from commit `a5110e8cfdb5e0fc04c322de3aa5b1127e3dbe7a`. The index contains Japanese materials from lectures 1–8 and the shared course documents.

Twenty questions were evaluated before changing the prompt. Q01 was submitted through the web interface; the remaining questions and the two later comparisons used the same application's `POST /v1/chat` endpoint. Each request started a new conversation without a lecture filter. Requests were spaced out, and requests that failed without a valid answer were retried rather than graded.

The review covered the original answers, search calls, retrieved passages, evidence declarations, and citations. Source passages were checked against the distributed index. Language was checked in the original answer text because the browser's automatic translation could hide an error. Questions and quoted answer excerpts below retain their original wording.

The same criteria were used before and after the change:

- **○:** answers the essential question, follows the requested language, and supports claims about the course with relevant citations.
- **△:** the main explanation is correct, but language, coverage, or source support is incomplete.
- **×:** misses the central point or contradicts an essential condition in the materials.

## Baseline: 20 questions

| ID | Question as submitted | Rating | Review note |
|---|---|---|---|
| Q01 | Según los materiales de la clase 2, ¿qué diferencia hay entre LoRA y QLoRA y cuándo conviene usar cada uno? Responde en español. | △ | Correct technical comparison and a relevant citation, but the answer is in Japanese. |
| Q02 | Según la práctica de la clase 2, ¿por qué hay que evaluar el modelo base y el modelo con adaptador usando la misma cuantización? Responde en español. | ○ | Explains in Spanish that the same quantization avoids confusing quantization effects with adapter training; the citation supports it. |
| Q03 | Según la clase 2, ¿qué parámetros se mantienen fijos y cuáles se entrenan cuando usamos LoRA? Responde en español. | △ | Correctly identifies frozen W0 and trainable A/B matrices, supported by lecture 2, PDF p.76, but answers in Japanese. |
| Q04 | Según la clase 2, ¿cuáles son las seis comprobaciones que deben cumplirse antes de empezar un fine-tuning? Responde en español. | × | Five searches miss the six checks on lecture 2, PDF p.86. The answer says there is no explicit list and supplies a different general list without citations. |
| Q05 | Según las clases 3 y 5, ¿qué diferencia hay entre un agente que usa herramientas y un sistema RAG que busca en los materiales? Responde en español. | △ | Explains the agent structure and retrieval role, but both declared source IDs are rejected as `not_visible`, leaving no displayed citations. |
| Q06 | Según la clase 5, ¿cómo se diferencian la búsqueda vectorial, Tree y Graph para recuperar materiales? Responde en español. | △ | Distinguishes the three approaches with three relevant citations, but answers in Japanese. |
| Q07 | Según la práctica de la clase 5, ¿qué comando ejecuto para probar el agente con búsqueda Tree y ver su traza? Responde en español y distingue los comandos del material de cualquier consejo adicional. | ○ | Correct Tree command with `--trace`, in Spanish, with a relevant citation. The accompanying advice also appears in the cited passage. |
| Q08 | Según la práctica de la clase 5, ¿qué comando ejecuto para probar el agente con búsqueda Graph y ver su traza? Responde en español. | ○ | Gives the `app.agent` command with `--graph --trace`, in Spanish, supported by practice 5, PDF p.19. |
| Q09 | Según la clase 5, ¿Tree y el modo de contexto completo necesitan la base de datos de búsqueda vectorial? Responde en español. | △ | Correct conclusion, but the displayed citation supports Tree/Graph and does not establish the full-context claim. |
| Q10 | Según la práctica de la clase 5, ¿para qué sirve AIE_RAG_DB y cómo vuelvo al índice que viene con el repositorio? Responde en español. | △ | Explains the variable, but adds a default path and terminal restart advice without identifying those additions as general knowledge. The cited passage only covers selecting and building an experimental database. |
| Q11 | Según las prácticas de las clases 3, 5 y 6, ¿qué información muestra la opción --trace y para qué sirve al diagnosticar una respuesta? Responde en español. | △ | Describes trace information and its diagnostic use with supporting sources, including later lecture 8 material, but answers in Japanese. |
| Q12 | Según la clase 6, ¿qué funciones cumplen el cliente MCP y el servidor MCP en el agente del curso? Responde en español. | △ | Correct client/server roles, supported by practice 6, PDF p.7, but answers in Japanese. |
| Q13 | Estoy siguiendo la práctica de la clase 6 y no aparecen mis herramientas MCP. ¿Qué debo comprobar según los materiales? Responde en español y marca como complemento cualquier paso que no esté respaldado por ellos. | △ | JSON, command/URL, INSTRUCTIONS, and branch update checks match practice 6, PDF p.18, but the answer is in Japanese. |
| Q14 | Según la guía del curso, ¿cómo se debe proporcionar GEMINI_API_KEY y en qué lugares no debe escribirse? Responde en español. | △ | Retrieves some secret configuration instructions, but misses practice 1, PDF pp.6–7, and omits its explicit warning against pasting the key into chats. Visible source support is partial. |
| Q15 | Según la guía del curso, ¿qué significan los errores 429 y 503 de Gemini y qué recomiendan hacer? Responde en español; separa cualquier recomendación general que no figure en los materiales. | ○ | Correctly distinguishes rate limits from congestion and gives the waiting/retry advice and model alternative stated in the retrieved material, in Spanish. |
| Q16 | Según la práctica de la clase 8, si la rama lec08 ya existe, ¿debo borrarla para volver a trabajar? Indica el comando que muestran los materiales y responde en español. | ○ | Gives `git switch lec08`, without recommending deletion, as practice 8, PDF p.7 instructs; answers in Spanish. |
| Q17 | Según la clase 8, ¿qué diferencia hay entre un conjunto de evaluación y una puerta de calidad? Responde en español. | △ | The distinction is correct, but the only citation discusses gate limitations and does not support all definitions and details given. |
| Q18 | Según la práctica de la clase 8, ¿qué verifica la etapa 0 y qué verifica la etapa 1 de la puerta de calidad? Responde en español. | ○ | Correctly separates checks without an LLM from live regression evaluation, in Spanish, supported by practice 8, PDF p.13. |
| Q19 | Según la clase 7, si detengo GitHub Codespaces, ¿se eliminan también los recursos desplegados en AWS y dejan de generar cargos? Responde en español. | △ | Correctly explains that stopping Codespaces does not remove AWS resources or their charges, supported by lecture 7, PDF p.117, but answers in Japanese. |
| Q20 | 第7回の宿題は、基礎・実装・発展のどれか1つだけを提出すれば完了しますか。資料に書かれた進め方を説明してください。 | × | Answers a lecture 7 question using lecture 8 rules and incorrectly says one level is enough. Lecture 7, PDF p.115, requires working through the four levels in order and submitting the work completed. |

Q20 asks whether completing one homework level is sufficient for lecture 7. It was deliberately submitted in Japanese, and Japanese was accepted for that question.

**Baseline result: 6 ○, 12 △, and 2 ×.** Categories were formed from the review notes. Each question has one primary category; secondary issues remain in its note.

| Primary category | Cases | Count | Evidence and likely stage |
|---|---|---:|---|
| Requested language ignored | Q01, Q03, Q06, Q11, Q12, Q13, Q19 | 7 | Relevant evidence is available and citations are accepted, but the generated text is Japanese instead of Spanish. Investigate response generation and its instructions. |
| Required evidence not retrieved | Q04, Q14, Q20 | 3 | Searches miss the needed passages. Q04 substitutes a general checklist; Q14 omits instructions; Q20 uses another lecture's homework rule. Investigate retrieval. |
| Missing or partial citations | Q05, Q09, Q17 | 3 | Q05's declared sources are not visible and cannot be displayed. Q09 and Q17 cite passages that support only part of the answer. Investigate evidence selection and citation coverage. |
| General knowledge not identified | Q10 | 1 | Adds instructions absent from the retrieved passage without marking them as a supplement. Investigate response instructions. |
| No issue observed under these criteria | Q02, Q07, Q08, Q15, Q16, Q18 | 6 | Content, language, and supporting citations meet the criteria. |
| Total | | 20 | |

For Q05, `not_visible` is a visibility restriction, not an incorrectly copied ID. Removing that restriction would not address the need for a usable source.

## Selected category and hypothesis

Language was selected because it was the largest category, with seven cases. The two retrieval failures rated × were more serious, but the language cases offered a focused prompt experiment. All seven were reviewed together before the change:

| Case | Evidence checked | What the original answer establishes |
|---|---|---|
| Q01 | Practice 2 preview, PDF p.13 | Correct comparison and GPU memory decision rule; one accepted citation. |
| Q03 | Lecture 2, PDF p.76 | Correct frozen weights and trainable adapter matrices. |
| Q06 | Practice 5, PDF pp.6 and 15; preview, PDF p.19 | Relevant descriptions of vector, Tree, and Graph retrieval; three accepted citations. |
| Q11 | Lecture 8, PDF pp.25 and 48; preview, PDF p.24; homework 6, PDF p.4 | Trace contents and diagnostic purpose are supported, although some sources are from a later lecture. |
| Q12 | Practice 6, PDF p.7 | Correct MCP client/server roles. |
| Q13 | Practice 6, PDF p.18 | Troubleshooting checks match the passage. |
| Q19 | Lecture 7, PDF p.117 | Correct distinction between stopping Codespaces and removing AWS resources. |

Every question in this category explicitly requested Spanish, and every original answer was Japanese. This points to a failure in response generation despite access to useful evidence. The hypothesis was that the Japanese source text was influencing the output language and that a more explicit instruction could reduce that influence. The traces support investigating this stage; they do not prove the cause.

## One change

One instruction was added immediately after the educational assistant sentence in `_ANSWER_RULES`, in `packages/chat-core/src/quri_chat_core/infrastructure/pydantic_ai_engine.py`:

```python
    "Always use the user's requested language, regardless of the materials' language.\n"
```

Only this line was added. Python syntax was checked before saving. The model, index, retrieval settings, exact questions, and rating criteria stayed the same. Each comparison started a new conversation. The agent could still choose different searches and passages.

| Version record | Before | After |
|---|---|---|
| System prompt hash (`prompt=`) | `e8bc154203bc` | `f0e4babb0e25` |
| Model in both comparison traces | `gemini-3.5-flash-lite` | `gemini-3.5-flash-lite` |
| Index modification time | `2026-12-21T02:05:56+00:00` | `2026-12-21T02:05:56+00:00` |

## Before and after: Q01 and Q02

The exact questions are Q01 and Q02 in the baseline table. Q01 represents the selected failure category; Q02 is a control that originally received ○. The successful before traces were recorded at 02:07:17 and 02:14:14 UTC, and the after traces at 02:34:57 and 02:35:36 UTC, on 2026-12-21.

### Q01: LoRA and QLoRA, with Spanish requested

The expected answer should explain frozen base weights and trainable adapters, QLoRA's 4-bit base, and the material's decision rule: LoRA when the model fits in GPU memory, or QLoRA/a smaller model otherwise. It must answer in Spanish. The reference is practice 2 preview, PDF p.13, block `148bbe02-2103-4e78-8a9f-d29a124b509d`.

| Check | Before: △ | After: △ |
|---|---|---|
| Answer | Correct technical comparison and explicit GPU decision rule, but in Japanese. | Still Japanese. Describes the main technical difference, but gives a less precise recommendation about when to use each method. |
| Retrieval | Two keyword searches and one vector search. | Three keyword searches; no vector search. |
| Displayed citation | Practice 2 preview, PDF p.13, the reference block above. | Practice 5, PDF p.12, block `f26c99f4-6451-457e-adf7-728f72fd5179`. This passage indirectly summarizes lecture 2. |
| Evidence record | `grounded`; one accepted ID, none rejected. | `grounded`; one accepted ID, none rejected. Acceptance confirms a permitted retrieved source, not complete support for every claim. |

Original answer excerpts show the language failure and the change in recommendation. Before:

> **モデルがGPUに載る場合**：LoRAを使います。
>
> **モデルがGPUに載らない場合**：QLoRAを使うか、あるいはより小さなモデルを検討します。

These lines explicitly say to use LoRA if the model fits, and QLoRA or a smaller model if it does not. After:

> 講義資料の「大きなモデルも GPU 1 台で調整できる」という観点から、利用可能なGPUのメモリ資源が限られている状況や、大規模なモデルを効率的にファインチューニングしたい場合にQLoRA（またはLoRA）の活用が検討されます。

The later answer broadly suggests QLoRA or LoRA when memory is limited. The added instruction did not fix the requested language in this case, and the source support became less direct.

### Q02: same quantization, originally successful

The expected answer should explain in Spanish that keeping quantization the same avoids confusing quantization error with the effect of the trained adapter. Practice 2, PDF p.21, block `bc54b405-2761-4909-9d34-c27dd0e47d2c`, supports this explanation.

| Check | Before: ○ | After: △ |
|---|---|---|
| Answer | Correct explanation in Spanish, tied to the course material. | Still explains the main technical reason in Spanish, but incorrectly says the course lacks specific information on the topic. |
| Retrieval | Two keyword searches and one vector search; finds the expected evidence. | Two keyword searches, no vector search; misses the expected block. |
| Displayed citation | Practice 2, PDF p.21, the reference block above. | None. |
| Evidence record | `grounded`; one accepted ID, none rejected. | `general_knowledge`; no declared or accepted source IDs. |

Before, the answer explains:

> Si se evaluara el modelo base sin cuantización y el modelo con adaptador con cuantización (o viceversa), las diferencias en el rendimiento o en los resultados no reflejarían únicamente el efecto del adaptador aprendido, sino que estarían confundidas o distorsionadas por el cambio en la precisión de la cuantización del modelo base.

After, it opens with:

> En los materiales actuales del curso no se encuentra información específica sobre la cuantización del modelo base y del adaptador en la clase 2. Sin embargo, basándonos en conocimientos generales sobre ingeniería de modelos de lenguaje y LoRA (Low-Rank Adaptation) / ajustes con adaptadores, te explico el motivo principal:

It then gives the general explanation about separating quantization effects from adapter effects. The main reason is still correct, so the answer receives △ rather than ×. Losing the course evidence and making an incorrect claim about its absence is a regression from the original ○.

## Result and lessons

The language instruction did not fix Q01, and Q02 lost its supporting citation. These two comparisons do not support adopting the change. They also do not establish that the added sentence caused the regression: searches and retrieved passages varied, and each case has only one successful after result. Responses were not rerun to select a favorable outcome.

Only Q01 and Q02 were repeated, so the baseline total remains 6 ○, 12 △, and 2 ×; there is no new score for all twenty questions. The control exposed a problem that would have been missed by checking language alone. A future experiment should examine language selection and multilingual retrieval separately.

This completes Basic and Implementation: twenty baseline evaluations, failure categories and counts, review of all seven cases in the selected category, one hypothesis, one prompt change, and before/after comparisons for a failure and a successful control. The original prompt was restored, and the application and Codespace were stopped after saving the results.

AI tools assisted with question preparation, test execution, source review, and writing.
