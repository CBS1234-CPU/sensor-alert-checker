"""온도 기록 CSV를 읽어 공장 온도 관제 요약을 출력한다."""

import csv
from pathlib import Path

THRESHOLD = 58
CSV_PATH = Path(__file__).resolve().parent / "sensor_log.csv"


def load_records(path=CSV_PATH):
    records = []
    with path.open(newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            records.append((row["시간"], float(row["온도"])))
    return records


def main():
    records = load_records()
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
