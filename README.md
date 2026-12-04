# ECHO-AI: A Multimodal Meeting Assistant for Clinical Tele-Education

ECHO-AI answers questions during Project ECHO tele-mentoring sessions. The
Zoom bot uses the spoken transcript, shared slides, PubMed, and prior-session
materials to answer questions about the discussion. The public web demo
provides PubMed search and answers with linked citations.

[Paper](ECHODemo.pdf) ·
[Public demo](https://chive-shrouded-gag.ngrok-free.dev/chat.html) ·
[Demo video (2:09)](https://www.youtube.com/watch?v=WwFCYDoYzm8) ·
[Reviewer access guide](REVIEWER_ACCESS.md)

<p align="center">
  <img src="website/assets/demo-interface.png" alt="ECHO-AI public PubMed chat interface" width="720" />
</p>

## Try ECHO-AI

- **PubMed chat.** Ask a literature question in the [public demo](https://chive-shrouded-gag.ngrok-free.dev/chat.html), then follow the PMID links to inspect the sources.
- **Zoom workflow.** The [screencast](https://www.youtube.com/watch?v=WwFCYDoYzm8) shows ECHO-AI responding in a meeting.
- **Recorded replay.** Open [`evaluation/recorded_replay/index.html`](evaluation/recorded_replay/index.html) from a local checkout to inspect paired responses when the screen image is missing. The viewer runs without Zoom or model services.

## Repository structure

| Path | Contents |
|---|---|
| [`meeting-bot/`](meeting-bot/) | Zoom RTMS capture, question routing, response generation, and synthetic replay |
| [`website/`](website/) | Public PubMed chat interface |
| [`evaluation/`](evaluation/) | Evaluation data, replay outputs, and offline verification |

## Local setup

The [meeting bot quick-start guide](meeting-bot/quick_start.md) covers Zoom
credentials, model endpoints, and startup. From the repository root:

```bash
cd meeting-bot
cp .env.example .env
npm ci
npm run build
npm start
```

Configure `.env` and start the model services described in the guide before
running the bot. With the bot running, start the literature website from a
second terminal at the repository root:

```bash
cd website
python3 -u server.py
```

The website uses port 8080 and defaults to a bot backend at
`http://127.0.0.1:3000`. For the synthetic meeting workflow, see
[the replay guide](meeting-bot/demo_replay/README.md).

## Evaluation and reproducibility

Five ECHO-AI team experts and four model judges rated the same 25
answers. See the [item index](evaluation/human_eval/item_ids.csv) and
[model scores](evaluation/frontier_baselines/m25_sheet_multijudge_scores.csv).

- [Recorded replays](evaluation/recorded_replay/) and [speech-recall results](evaluation/speech_recall_ablation/)
- [Saved routing decisions and timings](evaluation/routing_comparison/)
- [Citation attribution](evaluation/citation_faithfulness/) and [claim-level audit](evaluation/claim_level_audit/)

From the repository root, run:

```bash
python3 evaluation/verify_results.py
```

## License

The original source code is released under the [MIT License](LICENSE).
Model weights, Zoom components, and third-party dependencies retain their
own terms. ECHO-AI is intended for clinical education.
