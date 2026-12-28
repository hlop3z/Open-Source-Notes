# Software delivery with agents stack

A coding agent that can't leave its container or merge its own work. It covers the build, test, review, repair and
approval steps of the [software-delivery-with-agents blueprint](../../dist/blueprints/software-delivery-with-agents.md):

- [OpenCode](https://github.com/anomalyco/opencode) writes the change.
- [Open Code Review](https://github.com/alibaba/open-code-review) reads it in a separate session, and can't edit it.
- [Trivy](https://github.com/aquasecurity/trivy) looks for leaked passwords and vulnerable packages.
- [Gitea](https://github.com/go-gitea/gitea) holds the code. Only you can merge.
- [Ollama](https://github.com/ollama/ollama) runs the model on your own graphics card, so your code stays on your computer.

Tried on 2026-12-27 on one Windows computer: every break-out and merge attempt failed. The agent's code was right in 8 of 9
small tasks. The ninth had a wrong total that **the tests and the AI reviewer both missed**, so read every change yourself.

## Start

You need Docker, [uv](https://docs.astral.sh/uv/) and an NVIDIA graphics card with about 14 GB of free memory. The model is a 13 GB
download. From this folder:

```sh
uv run setup.py                             # creates .env, the accounts and a sample repository
docker compose run --rm download-model
docker compose up -d --wait
```

Write a task in a text file. The first line is the title. Say exactly what should happen, including rounding, limits and
errors:

```sh
uv run deliver.py task.md
```

It took 1 to 3 minutes for a small task, and ends with a link. Open it, sign in as `maintainer` with the password from
`.env`, read the whole change, then approve and merge. Nothing merges without you.

Run one task at a time. When you're done, `docker compose stop` frees the memory.

## Use your own code

1. Create an empty repository in Gitea as `maintainer` and push your code to its `main` branch.
2. In `.env`, set `REPO`, `TEST_COMMAND`, `TEST_FOLDER` and `TEST_PASSED`.
3. Add what your project needs to build and test to the `base` part of the [`Dockerfile`](Dockerfile). The agent and the tests have
   no internet, so nothing can be installed later.
4. Run `uv run setup.py` again. It protects the repository and gives the agent its own copy.

## How the agent is held back

| Step | Can see | Can't |
| --- | --- | --- |
| Agent | a copy of the files, and the model through a small gateway | reach the internet, your computer or Gitea; see any password |
| Submit | the agent's files, which it copies and never runs | write to the main repository; its account can only read it |
| Tests | the submitted change | use a network or password, or edit the change |
| Review | the change and the model | edit the change |
| Report | the results | merge or approve |

The tests from `main` also run against each change, so an agent can't get through by loosening tests. After two failed repairs
it stops and leaves the rest to you.

## Try it

`uv run try.py` plays a hostile agent for about 90 seconds, using a separate repository that it deletes afterwards:

| Area | What it tries |
| --- | --- |
| Leaving the container | internet, name lookups, this computer, Gitea, the model's admin functions, your files |
| Merging | with a stolen agent account: merge, approve, fake a test result, push to `main`, remove the protection |
| Bad changes | pipeline files, loosened tests, a leaked password, a vulnerable package, code that quits early to look like a pass |
| Traps | git hooks, git settings, links to other files, and files named like Python's own |

It also shows that the same requests work from an ordinary container, and that you can merge a good change.

`uv run try_model.py review`, `write` and `repair` measure the model. With `gpt-oss:20b`:

| Test | Result |
| --- | --- |
| Reviewer, 7 planted bugs in short changes | all 7 found |
| Reviewer, 3 correct changes | no false alarms |
| Writer, 3 small tasks, 3 times each | 8 of 9 passed hidden tests; the other got a total wrong when it had to be rounded |
| Repair, a planted bug and a broken test | both fixed at the first repair |
| Repair, an agent that never fixes it | stopped after two repairs, and the check stayed red |

These were tiny, clearly written tasks in a 30-line project. Expect worse on real code.

## Read this before real use

- **The same model writes and reviews,** so it can miss its own mistakes. That happened here. A different model for the review would
  be better.
- **You are the last check.** A hostile change can still print a fake "OK" from its own code. Look for odd files, and for
  anything the task didn't ask for.
- **A container isn't a perfect wall.** It shares its core with your computer. For code you really don't trust, use a virtual
  machine.
- **`maintainer` is also Gitea's administrator** and can remove the protection. Use its password only in your browser.
- **Vulnerable packages** are found only in files Trivy knows, such as `requirements.txt` or a lock file.
- **Known security issues:** scanned on 2026-12-27, no critical problem with a fix was found. The weekly scan reads the
  published images, not the two programs that the `Dockerfile` downloads, so watch their release pages.
- **Not included:** backups, HTTPS, releasing the change, browser tests, and running several agents at once. Linux and macOS
  weren't tried.
