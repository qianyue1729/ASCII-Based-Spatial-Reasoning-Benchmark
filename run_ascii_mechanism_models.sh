#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EVAL_DIR="$ROOT_DIR/evaluation"
RESULT_DIR="$ROOT_DIR/Result"
TASK="ascii_mechanism"
PROGRESS_FILE="${PROGRESS_FILE:-$RESULT_DIR/${TASK}_progress.log}"

# 可选：限制每个任务评测样本数（不设置则跑全量）
MAX_SAMPLES="${MAX_SAMPLES:-}"  # 例如：export MAX_SAMPLES=50

# 可选：只跑某一个provider/模型（用于验证）
ONLY_PROVIDER="${ONLY_PROVIDER:-}"   # 例如：export ONLY_PROVIDER=yunwu
ONLY_MODEL="${ONLY_MODEL:-}"         # 例如：export ONLY_MODEL=gpt-4o

# 可选：为本次运行增加tag（用于区分“验证/正式”等）
RUN_TAG="${RUN_TAG:-}"               # 例如：export RUN_TAG=verify

# 可选：是否保留结果（默认保留）。验证跑完如果你想自动删除，可 export KEEP_RESULTS=0
KEEP_RESULTS="${KEEP_RESULTS:-1}"

# 需要评测的模型列表：每行一个，格式：provider|model
# provider 目前支持：yunwu / siliconflow
MODELS=(
  "siliconflow|deepseek-ai/DeepSeek-V3.2"
)

sanitize_model_name() {
  # 目录名不区分provider，只用model名，并把 / 替换为 _
  echo "$1" | sed 's|/|_|g'
}

timestamp() {
  date +"%Y%m%d_%H%M%S"
}

run_one() {
  local provider="$1"
  local model="$2"

  local model_dir
  model_dir="$(sanitize_model_name "$model")"

  local out_dir="$RESULT_DIR/$model_dir/$TASK"
  mkdir -p "$out_dir"

  local ts
  ts="$(timestamp)"

  if [[ -n "$RUN_TAG" ]]; then
    ts="${ts}_${RUN_TAG}"
  fi

  local raw_json="$out_dir/${model_dir}_${ts}_raw.json"
  local summary_csv="$out_dir/${model_dir}_${ts}_summary.csv"
  local detailed_json="$out_dir/${model_dir}_${ts}_detailed.json"

  echo "============================================================"
  echo "[RUN] provider=$provider model=$model task=$TASK"
  echo "[OUT] $out_dir"
  echo "============================================================"

  local max_args=()
  if [[ -n "$MAX_SAMPLES" ]]; then
    max_args=("--max-samples" "$MAX_SAMPLES")
  fi

  # 1) 运行评测（保存原始JSON，便于离线重算）
  python3 "$EVAL_DIR/run_evaluation.py" \
    --provider "$provider" \
    --model "$model" \
    --scenarios "$TASK" \
    "${max_args[@]}" \
    --output "$raw_json"

  # 2) 将 raw.json 转成你历史结果一致的 summary.csv / detailed.json
  python3 - "$provider" "$model" "$ts" "$raw_json" "$summary_csv" "$detailed_json" <<'PY'
import csv
import json
import sys

provider, model, ts, raw_json, summary_csv, detailed_json = sys.argv[1:]

with open(raw_json, 'r', encoding='utf-8') as f:
    data = json.load(f)

# raw schema from evaluation/ascii_evaluator.py::save_results
# {
#   evaluation_info: {...},
#   statistics: {...},
#   detailed_results: [{sample_id, scenario, difficulty, question_type, predicted_answer, correct_answer, is_correct, response_time, error_message}]
# }
rows = data.get('detailed_results', [])

# write summary.csv
with open(summary_csv, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(
        f,
        fieldnames=[
            'sample_id',
            'question_type',
            'is_correct',
            'response_time',
            'expected_answer',
            'model_answer',
            'error',
        ],
    )
    w.writeheader()
    for r in rows:
        w.writerow({
            'sample_id': r.get('sample_id', ''),
            'question_type': r.get('question_type', ''),
            'is_correct': r.get('is_correct', False),
            'response_time': r.get('response_time', 0.0),
            'expected_answer': r.get('correct_answer', ''),
            'model_answer': r.get('predicted_answer', ''),
            'error': r.get('error_message', '') or None,
        })

# write detailed.json (compatible with之前results_large_scale的结构)
with open(detailed_json, 'w', encoding='utf-8') as f:
    json.dump(
        {
            'metadata': {
                'provider': provider,
                'model': model,
                'timestamp': ts,
                'total_questions': len(rows),
            },
            'results': [
                {
                    'sample_id': r.get('sample_id', ''),
                    'question_type': r.get('question_type', ''),
                    'question': None,
                    'expected_answer': r.get('correct_answer', ''),
                    'model_answer': r.get('predicted_answer', ''),
                    'is_correct': r.get('is_correct', False),
                    'response_time': r.get('response_time', 0.0),
                    'error': r.get('error_message', '') or None,
                }
                for r in rows
            ],
        },
        f,
        indent=2,
        ensure_ascii=False,
    )

print('[OK] wrote')
print(' -', summary_csv)
print(' -', detailed_json)
PY

  if [[ "$KEEP_RESULTS" != "1" ]]; then
    rm -f "$raw_json" "$summary_csv" "$detailed_json"
    echo "[CLEAN] removed results for $provider/$model ($ts)"
  fi

  if [[ -n "$PROGRESS_FILE" ]]; then
    mkdir -p "$(dirname "$PROGRESS_FILE")"
    printf "%s\tprovider=%s\tmodel=%s\tsummary=%s\tdetailed=%s\n" \
      "$(date +"%Y-%m-%d %H:%M:%S")" "$provider" "$model" "$summary_csv" "$detailed_json" \
      >> "$PROGRESS_FILE"
  fi
}

print_progress_bar() {
  local current="$1"
  local total="$2"
  local width="${3:-40}"
  local percent=$(( total > 0 ? current * 100 / total : 0 ))
  local filled=$(( total > 0 ? current * width / total : 0 ))
  local empty=$(( width - filled ))
  local filled_bar=""
  local empty_bar=""
  if (( filled > 0 )); then
    printf -v filled_bar "%*s" "$filled" ""
    filled_bar=${filled_bar// /#}
  fi
  if (( empty > 0 )); then
    printf -v empty_bar "%*s" "$empty" ""
    empty_bar=${empty_bar// /-}
  fi
  printf "\r[%s%s] %3d%% (%d/%d)" "$filled_bar" "$empty_bar" "$percent" "$current" "$total"
  if [[ "$current" -eq "$total" ]]; then
    printf "\n"
  fi
}

mkdir -p "$RESULT_DIR"

filtered_specs=()
for spec in "${MODELS[@]}"; do
  provider="${spec%%|*}"
  model="${spec#*|}"

  if [[ -n "$ONLY_PROVIDER" && "$provider" != "$ONLY_PROVIDER" ]]; then
    continue
  fi

  if [[ -n "$ONLY_MODEL" && "$model" != "$ONLY_MODEL" ]]; then
    continue
  fi

  filtered_specs+=("$provider|$model")
done

total_models=${#filtered_specs[@]}
if (( total_models == 0 )); then
  echo "No models match the current filters."
  exit 0
fi

: > "$PROGRESS_FILE"
echo "# Progress log for $TASK run at $(date +"%Y-%m-%d %H:%M:%S")" >> "$PROGRESS_FILE"
echo "# Results dir: $RESULT_DIR" >> "$PROGRESS_FILE"

echo "Selected $total_models model(s). Progress log: $PROGRESS_FILE"
print_progress_bar 0 "$total_models"

completed=0
for spec in "${filtered_specs[@]}"; do
  provider="${spec%%|*}"
  model="${spec#*|}"

  run_one "$provider" "$model"
  completed=$((completed + 1))
  print_progress_bar "$completed" "$total_models"
done

echo -e "\nAll done. Results are under: $RESULT_DIR"
