# AGENTS.md — rules for the two AI developers

> สรุปภาษาไทย: repo นี้มี AI ทำงานแค่ 2 ตัว คือ Claude (หน้าเว็บ) และ ChatGPT Codex (หลังบ้าน)
> ทุกครั้งก่อนเริ่มงานต้องอ่าน `STATUS.md` จองงาน แล้วตรวจว่าจองสำเร็จก่อนลงมือ
> ส่งงานผ่าน Pull Request พร้อมผลทดสอบ ห้าม force push ห้ามเขียนทับงานอีกฝ่าย
> ห้ามเอาข้อมูลผู้ป่วยจริง รหัสผ่าน API key หรือความลับองค์กรขึ้น repo (repo นี้เป็น public)

This repository is developed by **exactly two AI agents**. No other AI or bot may push code here.
The human owner (Nut) approves and merges.

## 1. Who owns what

| Area | Owner | Branch prefix |
|---|---|---|
| UI/UX, frontend code (HTML/CSS/JS), design system, typography, animation, responsive design, accessibility of pages, page copy layout | **Claude** | `claude/*` |
| Backend, database, booking, CRM, automation, API integration, security, testing (incl. CI), deployment, hosting config | **ChatGPT Codex** | `codex/*` |
| `STATUS.md`, `AGENTS.md`, `ARCHITECTURE.md`, `REQUIREMENTS.md`, `docs/API_CONTRACT.md`, `docs/openapi.yaml` | **Shared** — either agent may edit, see §6 | either |

- Do not edit files in the other agent's area. If you need a change there, add a task to `STATUS.md`
  assigned to the other agent and describe exactly what you need.
- Frontend lives in `site/`, `colorectal-risk-quiz/` and the root `index.html` (link page).
  Backend lives in `api/` and `db/` (with its tests in `tests/`). `.github/workflows/` belongs to Codex.

## 2. Branches

- `main` — only reviewed code that passed its tests. Not deployed on push: the GitHub Pages workflow (`.github/workflows/pages.yml`) runs by hand only (`workflow_dispatch`) until the owner launches the site.
- `claude/<task-id>-<short-name>` — Claude's work, e.g. `claude/T-201-design-tokens`.
- `codex/<task-id>-<short-name>` — Codex's work, e.g. `codex/T-301-booking-api`.
- Never push to the other agent's branches. Never rebase or rewrite a branch you did not create.
- The only commits allowed directly on `main` are **board commits** (see §3): a commit that changes `STATUS.md` only.

## 3. Before you start any work (claim protocol)

1. `git fetch origin && git checkout main && git pull --ff-only`
2. Read `STATUS.md` fully, then the handoff note of the task you will take (`docs/handoff/<task-id>.md`, if any).
3. Pick a task whose **Owner** is you (or `either`) and whose **State** is `free`.
   If its `Depends on` tasks are not `done`, pick another one.
4. Claim it: in `STATUS.md` set State `claimed`, Claimed by `claude` or `codex`, Since = UTC date-time.
   Commit **only that change** on `main` with message `board: claim T-xxx (claude|codex)` and push **without force**.
5. Verify the claim landed: `git fetch origin && git show origin/main:STATUS.md | grep 'T-xxx'` must show your name.
   - If the push was rejected (non-fast-forward), someone else changed the board: `git pull --ff-only`, re-read, go back to step 3.
   - If the row shows the other agent, it is theirs. Pick another task.
6. Only now create your branch and start.

A claim with no commit on its branch for **72 hours** may be released by the owner (Nut) or by the other agent
after writing a note in the task's handoff file.

## 4. While working — keep progress resumable

Write as if your conversation will be lost and the other AI must continue tomorrow.

- Keep `docs/handoff/<task-id>.md` up to date: goal, decisions and why, what is done, what is left,
  exact next step, how to run/test it. Update it **before every push**.
- Add one line to the **Log** at the bottom of `STATUS.md` (via a board commit) when you claim, open a PR, get blocked, or finish.
- When passing work between Claude and Codex, link the source PR and handoff in the next task.
  Say what is on `main`, what exists only in a preview, and how to test the difference.
  Leave the task `free` until the receiving developer claims it under §3 and records their branch.
  A planned next step is not an acknowledgement. Recheck against current `main` after parallel PRs land.
- Small commits with clear messages: `T-xxx: what changed`.

## 5. Delivering work (Pull Requests)

- Open a PR from your branch into `main`. Title: `T-xxx: <summary>`.
- The PR description must include: what changed (before / after), how it was tested, **test results** (commands + output summary),
  screenshots for UI changes (mobile 390 px and desktop), and the `STATUS.md` change you expect.
- Set the task State to `review` in the same PR or a board commit.
- **Never merge a PR whose tests fail.** Never merge your own PR without the owner's OK.
  The other agent may review; the owner (Nut) merges.
- **No force push** to any shared branch (`main`, the other agent's branches). Do not resolve conflicts by deleting the other agent's work.
- After merge: set State `done` in `STATUS.md` with the PR link.

## 6. Shared files and the API contract

- `docs/API_CONTRACT.md` and `docs/openapi.yaml` are the single agreement between frontend and backend.
- Changing the contract = its own PR titled `contract: ...`, describing the change and the impact on the other side.
  Breaking changes need a new version (`/api/v2`) or the other agent's agreement written in the PR.
- Since T-219 (14 Dec 2026) the website has no backend: forms hand off to LINE @bknmuk or WhatsApp. `site/mock/` was removed.

## 7. Hard rules — never commit these

This repository is **public**. Anyone on the internet can read every file and every commit.

- No real patient data of any kind (names, phone numbers, ID numbers, HN, photos, results, chat logs). Use obviously fake data only.
- No passwords, API keys, tokens, LINE channel secrets, database URLs, private keys, `.env` files.
  Secrets go in GitHub Actions secrets or the hosting provider's secret store, never in the repo.
- No confidential company information (internal prices not yet published, revenue, staff data, contracts).
- If something secret is committed by mistake: stop, tell the owner, and rotate the secret. Deleting the file is not enough.
- Medical content must follow Thai medical-advertising rules (no guaranteed results, no before/after claims, no misleading claims)
  and PDPA (consent before collecting personal data, collect the minimum).

## 8. Definition of done

A task is done when: its PR is merged into `main`, its tests passed, the page works on mobile and desktop,
`STATUS.md` says `done` with the PR link, and the handoff note says how to run and change it.
