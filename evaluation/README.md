# ECHO-AI evaluation

Five experts on the ECHO-AI team rated 25 answers. Their equal-weight
mean was 3.36 out of 5. Four model judges scored the same answers.

- [Rating protocol](human_eval/PROTOCOL.md), [rubric](human_eval/RUBRIC.md), and [item index](human_eval/item_ids.csv)
- [Human scores and agreement by question type](human_eval/results_m25.json)
- [Item-level model scores](frontier_baselines/m25_sheet_multijudge_scores.csv) and [model means](frontier_baselines/m25_sheet_multijudge_summary.json)
- [Post-demo questionnaire](education_outcomes/facilitator_survey_likert_summary.csv)
- [Recorded replays](recorded_replay/), [speech recall](speech_recall_ablation/), [routing](routing_comparison/), and [citation audit](citation_faithfulness/)

Run \`python3 evaluation/verify_results.py\` from the repository root
to check the archived no-frame and citation results and recompute
the four model means from the score CSV. Human ratings are released
as aggregates. The earlier 13-answer packet remains available for reference.
