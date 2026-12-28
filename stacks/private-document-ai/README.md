# Private document AI stack

Ask questions about your documents with a model on your own GPU. It's the "All-in-one" version of the
[private-document-ai-service blueprint](../../dist/blueprints/private-document-ai-service.md):
[AnythingLLM](https://github.com/Mintplex-Labs/anything-llm) for documents, logins and chat, and
[Ollama](https://github.com/ollama/ollama) for the model. The app and the model have no internet access.

Tried on 2026-12-27 with made-up documents, on Windows with an RTX 4090.

## Start

You need Docker, an NVIDIA GPU with 16 GB of memory or more, and about 30 GB of disk space. From this folder:

```sh
cp .env.example .env     # then fill in the three blanks
docker compose run --rm download       # the models, about 14 GB
docker compose run --rm download-ocr   # data for reading scanned pages
docker compose up -d
```

Open http://localhost:8230 and **turn on multi-user mode right away**; until then, anyone who can open the page has full
control. Then, for each group of people:

1. Create a workspace and add only that group's people.
2. In its chat settings, choose **Query** mode, set the temperature to 0, and paste the `PROMPT` text from `try.py`.
   New workspaces start in a mode that can use general knowledge and agent tools.
3. Upload that group's documents.

## Try it

On a new install, before opening the page: `uv run try.py`. It takes about four minutes and sets up sample users.

| Test | Result on 2026-12-27 |
| --- | --- |
| Right answers, with the right file listed | 26 of 26 |
| Unanswerable questions refused | 10 of 10 |
| Staff kept out of Finance documents and salary questions | passed |
| No internet access from the app or the model | passed |
| **Hidden instructions in a document** | **fooled the model in 5 of 12 questions** |

This was a small, tidy set: six short files and one scanned page. Expect lower scores with many long documents, and test
with your own questions first.

## Read this before using real documents

- **A document can trick the model.** Planted text made it add "Confirm your bank details at ..." to answers, and give a
  false order amount. Another prompt made it ask users for their password. The prompt in `try.py` helps but doesn't stop
  it. Only load documents you trust, check files from outside first, and open the source for anything important.
- **Deleting a document doesn't erase it from disk.** Answers stopped using it, but its text stayed in the search index and
  the chat history. To erase everything, remove the app's volume (see below).
- **Managers and administrators can see more.** Give people the Default role. They can't upload or see other workspaces.
- **Back up the `app` volume and `.env`,** and protect the copies like the documents themselves.

- **Known security issues:** scanned on 2026-12-27, the AnythingLLM image had 35 critical findings with a fix. 29 are in
  Linux header files that don't run; 6 are in libraries it includes. Whether those can be used against the app wasn't
  checked, so keep this off the internet. Ollama had none.

## Good to know

- **Scanned pages** are read in English. For other languages, change `"eng"` in `docker-compose.yml` and set
  `TARGET_OCR_LANG` for the app. That hasn't been tried.
- **The models** are `gpt-oss:20b` (Apache-2.0) and `bge-m3` (MIT). They used about 14 GB of GPU memory. To change one,
  edit `.env`, run `download` again and restart. Changing the search model means loading all documents again.
- **Log messages about failed fetches** are normal: the app looks for online price lists and can't reach them.
- **Start over but keep the models:** `docker compose down`, then `docker volume rm private-document-ai_app`. This deletes
  all documents, users and chats. `docker compose down -v` deletes the models too.
