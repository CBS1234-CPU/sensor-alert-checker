"""온도 기록 CSV를 읽어 공장 온도 관제 요약을 출력한다."""

import csv
from html import escape
from pathlib import Path

THRESHOLD = 58
CSV_PATH = Path(__file__).resolve().parent / "sensor_log.csv"


def load_records(path=CSV_PATH):
    records = []
    with path.open(newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            records.append((row["시간"], float(row["온도"])))
    return records


def render_html(records):
    """기존 CSV 측정값으로 오프라인 HTML 보고서를 만든다."""
    ordered = sorted(records, key=lambda item: item[0])
    count = len(ordered)
    average = f"{sum(temp for _, temp in records) / count:.1f}°C" if count else "기록 없음"
    peak_time, peak_temp = max(records, key=lambda item: item[1]) if count else ("", 0)
    peak_label = f"{peak_temp:.1f}°C · {escape(peak_time)}" if count else "기록 없음"
    alerts = sum(temp > THRESHOLD for _, temp in records)
    maximum = max((temp for _, temp in ordered), default=THRESHOLD)
    baseline = 45.0
    upper = max(65.0, maximum, float(THRESHOLD) + 1)
    scale = upper - baseline
    threshold_position = (THRESHOLD - baseline) / scale * 100

    graph = []
    rows = []
    for time, temp in ordered:
        is_alert = temp > THRESHOLD
        width = min(100, max(0, (temp - baseline) / scale * 100))
        class_name = "alert" if is_alert else "normal"
        safe_time = escape(time)
        label = "경보" if is_alert else "정상"
        graph.append(
            f'<div class="graph-row"><span class="time">{safe_time}</span>'
            f'<div class="track"><div class="bar {class_name}" style="width:{width:.2f}%"></div>'
            f'<span class="threshold-line" style="left:{threshold_position:.4f}%" aria-hidden="true"></span></div>'
            f'<span class="reading">{temp:.1f}°C</span></div>'
        )
        rows.append(
            f'<tr><td>{safe_time}</td><td>{temp:.1f}°C</td>'
            f'<td><span class="badge {class_name}">{label}</span></td></tr>'
        )

    graph_markup = "\n".join(graph) if graph else '<p class="empty">측정 기록이 없습니다.</p>'
    table_markup = "\n".join(rows) if rows else '<tr><td colspan="3">측정 기록이 없습니다.</td></tr>'

    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>우리 공장 온도 관제판</title>
<style>
:root {{ color-scheme: light; font-family: Arial, "Malgun Gothic", sans-serif; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: #f0f5ff; color: #1c2b45; }}
header {{ background: linear-gradient(110deg, #164a94, #2877ca); color: white; padding: 34px max(18px, calc((100% - 1100px)/2)); }}
header h1 {{ margin: 0 0 8px; font-size: 30px; }}
header p {{ margin: 0; opacity: .9; }}
main {{ max-width: 1100px; margin: 28px auto; padding: 0 18px 36px; }}
.cards {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 15px; }}
.card, section {{ background: #fff; border-radius: 14px; padding: 22px; box-shadow: 0 6px 23px #1f4c8620; }}
.card .label {{ color: #48617e; font-size: 14px; }}
.card .value {{ margin-top: 12px; font-size: 23px; font-weight: 750; color: #154b93; overflow-wrap: anywhere; }}
section {{ margin-top: 22px; }}
h2 {{ margin-top: 0; font-size: 21px; }}
.legend {{ color: #576d88; font-size: 13px; margin-bottom: 22px; }}
.graph-row {{ display: flex; align-items: center; gap: 12px; margin: 12px 0; }}
.time {{ flex: 0 0 55px; font-variant-numeric: tabular-nums; }}
.track {{ position: relative; flex: 1; height: 19px; border-radius: 7px; overflow: hidden; background: #e7effa; }}
.threshold-line {{ position: absolute; top: 0; bottom: 0; border-left: 2px dashed #172b4d; z-index: 1; }}
.axis-row {{ display: flex; gap: 12px; align-items: center; font-size: 12px; color: #48617e; }}
.axis {{ position: relative; flex: 1; height: 28px; }}
.axis span {{ position: absolute; white-space: nowrap; }}
.axis-start {{ left: 0; }}
.axis-threshold {{ transform: translateX(-50%); font-weight: bold; }}
.axis-end {{ right: 0; }}
.bar {{ height: 100%; border-radius: 7px; }}
.bar.normal {{ background: #2877ca; }}
.bar.alert {{ background: #db384b; }}
.reading {{ flex: 0 0 65px; text-align: right; font-variant-numeric: tabular-nums; }}
table {{ border-collapse: collapse; width: 100%; text-align: left; }}
th, td {{ padding: 13px; border-bottom: 1px solid #e5ecf5; }}
th {{ background: #ecf3ff; color: #1a4e90; }}
.badge {{ padding: 5px 10px; border-radius: 20px; font-size: 13px; font-weight: 600; }}
.badge.normal {{ background: #e7f2ff; color: #175eaa; }}
.badge.alert {{ background: #ffe8ec; color: #ad2134; }}
.empty {{ color: #61738c; }}
@media(max-width: 750px) {{ .cards {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
@media(max-width: 420px) {{ .cards {{ grid-template-columns: 1fr; }} .card {{ padding: 17px; }} }}
</style>
</head>
<body>
<header><h1>우리 공장 온도 관제판</h1><p>센서 온도 기록 · 기준값 {THRESHOLD}°C 초과 시 경보</p></header>
<main>
<div class="cards">
  <div class="card"><div class="label">기록 수</div><div class="value">{count}건</div></div>
  <div class="card"><div class="label">평균 온도</div><div class="value">{average}</div></div>
  <div class="card"><div class="label">최고 온도 · 시간</div><div class="value">{peak_label}</div></div>
  <div class="card"><div class="label">경보 수</div><div class="value">{alerts}회</div></div>
</div>
<section><h2>시간별 온도 막대 그래프</h2>
<p class="legend">45°C 기준 막대 · 파란색: 정상 · 빨간색: {THRESHOLD}°C 초과 · 점선: 경보 기준선</p>
<div class="axis-row"><span class="time"></span><div class="axis">
<span class="axis-start">{baseline:g}°C</span>
<span class="axis-threshold" style="left:{threshold_position:.4f}%">{THRESHOLD}°C</span>
<span class="axis-end">{upper:g}°C</span>
</div><span class="reading"></span></div>
{graph_markup}
</section>
<section><h2>전체 센서 기록</h2>
<table><thead><tr><th>시간</th><th>온도</th><th>상태</th></tr></thead>
<tbody>{table_markup}</tbody></table>
</section>
</main>
</body>
</html>
"""


def main():
    records = load_records()
    report_path = CSV_PATH.with_name("report.html")
    report_path.write_text(render_html(records), encoding="utf-8")
    print("우리 공장 온도 관제판")
    print(f"기록 수: {len(records)}건")

    if not records:
        print("평균 온도: 기록 없음")
        print("최고 온도: 기록 없음")
        print(f"기준값 {THRESHOLD}도 초과 횟수: 0회")
        return

    average = sum(temperature for _, temperature in records) / len(records)
    hottest_time, hottest_temperature = max(records, key=lambda record: record[1])
    alerts = sum(temperature > THRESHOLD for _, temperature in records)

    print(f"평균 온도: {average:.1f}도")
    print(f"최고 온도: {hottest_time} {hottest_temperature:.1f}도")
    print(f"기준값 {THRESHOLD}도 초과 횟수: {alerts}회")

    print("\n시간별 온도 상황판")
    for time, temperature in sorted(records, key=lambda record: record[0]):
        bar_length = max(0, int(temperature - 45))
        bar = "■" * bar_length
        alert_label = " 경보" if temperature > THRESHOLD else ""
        print(f"{time} {temperature:.1f}도 {bar}{alert_label}")


if __name__ == "__main__":
    main()
