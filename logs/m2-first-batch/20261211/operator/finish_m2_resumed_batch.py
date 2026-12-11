"""Watch the existing queue, then archive evidence. Never launches GPU work."""
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/'MiniCPM/course/results/m2-first-batch-20261211'
TARGET = ROOT/'minicpm-course-docs/logs/m2-first-batch/20261211'
JOBS = ['e01-int8-performance', 'e01-int8-quality', 'e01-nf4-performance',
        'e01-nf4-quality', 'e02-fp16-cache-off']


def queue_running():
    for process in psutil.process_iter(['cmdline']):
        try:
            args = process.info['cmdline'] or []
            if any(Path(arg).name == 'resume_m2_first_batch.py' for arg in args):
                return True
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            continue
    return False


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')


while queue_running():
    time.sleep(15)

with (TARGET/'archive-resume-console.log').open('wb') as stream:
    result = subprocess.run([sys.executable, '-B', str(ROOT/'tmp/archive_m2_completed.py')],
                            cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)

states = {}
for name in JOBS:
    folder = BASE/name
    run_exit = json.loads((folder/'exit-code.json').read_bytes()) if (folder/'exit-code.json').exists() else None
    compare_exit = json.loads((folder/'comparison-exit.json').read_bytes()) if (folder/'comparison-exit.json').exists() else None
    states[name] = dict(run_exit=run_exit, comparison_exit=compare_exit,
                        status='completed' if run_exit == 0 and compare_exit == 0 else
                        'stopped_or_failed' if folder.exists() else 'not_started')
all_done = all(value['status'] == 'completed' for value in states.values())
write_json(TARGET/'queue-status.json', dict(updated_utc=datetime.now(timezone.utc).isoformat(),
           all_jobs_completed=all_done, archive_exit=result.returncode, jobs=states,
           final_A_review='pending', gpu_jobs_started_by_this_watcher=0,
           queue_status=('completed' if all_done else 'paused_by_user' if (BASE/'pause-after-current.flag').exists() else 'stopped_needs_review')))

lines = ['# M2首批自动汇总（待A最终审阅）', '',
         f'执行提交：`861b625f42270c82cd1b99696a46f5b81782750b`。队列全部完成：{all_done}。', '',
         '此文件由已有记录派生，不启动任何模型实验。原始JSONL和配置保留，M2仍有E04/E05待办。', '',
         '| 配置 | 执行状态 |', '| --- | --- |']
for name, state in states.items():
    lines.append(f"| {name} | {state['status']} |")
if result.returncode == 0:
    reports = json.loads((TARGET/'completed-results.json').read_bytes())
    for report in reports:
        lines += ['', f"## {report['name']}", '',
                  f"run_id：`{report['run_id']}`。记录SHA256：`{report['records_sha256']}`。",
                  f"失败{report['failures']}，与参考文本不同{report['changed_outputs']}/{report['compared_outputs']}条。",
                  f"[原始记录]({report['name']}/records.jsonl) · [配置]({report['name']}/config.json) · [完整分析]({report['name']}/analysis.json)"]
        if 'quality' in report:
            q = report['quality']
            lines += [f"正确{q['correct']}/520（{q['accuracy']:.2%}），相对FP16 {report['accuracy_delta_pp']:+.2f}个百分点。",
                      f"有效答错{q['valid_wrong']}、无效{q['invalid_outputs']}、失败{q['failures']}，选项分布{q['option_distribution']}。",
                      f"运行前规定的质量候选阈值是否达到：{report['quality_candidate_threshold_passed']}。强A选项偏向限制仍适用。"]
        else:
            rate = report['statistics']['batch_tokens_per_s']
            lines += [f"5轮调用吞吐均值{rate['mean']:.3f} token/s，样本标准差{rate['stdev']:.3f}。",
                      f"参考吞吐均值{report['baseline_mean_tokens_per_s']:.3f} token/s，观测变化{report['observed_throughput_change_percent']:+.2f}%。",
                      f"正式轮总生成token数{report['generated_tokens']}；峰值内存（MiB）：{report['max_peaks_mib']}。"]
            if report['outputs_need_review']:
                lines += ['缓存开关出现文本差异，需先核对差异；这里的吞吐变化不是已验收的等输出加速结论。']
lines += ['', '同步调用耗时包含编码、生成、解码；TTFT、纯解码吞吐和独立请求延迟未作为正式指标。没有因低收益或低分自动重复实验。', '']
(TARGET/'RESULTS.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')
print(json.dumps(dict(all_jobs_completed=all_done, archive_exit=result.returncode, jobs=states), ensure_ascii=False), flush=True)
sys.exit(result.returncode or (0 if all_done else 1))
