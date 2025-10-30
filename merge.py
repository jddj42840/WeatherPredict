import pandas as pd
import glob
import os

folder_path = r"E:\Google下載\Weather_history"
pattern = os.path.join(folder_path, "467490-*.csv")
print("搜尋樣式：", pattern)

files = sorted(glob.glob(pattern))
print("找到的檔案：", files)

if not files:
    raise FileNotFoundError("⚠️ 沒找到任何 467490-*.csv 檔案，請確認路徑。")

all_data = []

for file in files:
    filename = os.path.basename(file)
    parts = filename.replace(".csv", "").split('-')
    date_str = "-".join(parts[-3:])
    date = pd.to_datetime(date_str)

    print(f"➡️ 處理檔案：{filename}（日期 {date_str}）")

    # 讀取 CSV（跳過第二行英文欄位）
    df = pd.read_csv(file, skiprows=[1])

    if len(df) == 0:
        print("⚠️ 檔案內沒有資料，略過")
        continue

    # 欄位重新命名
    df = df.rename(columns={
        "觀測時間(hour)": "hour",
        "氣溫(℃)": "temperature (°C)",
        "相對溼度(%)": "humidity (%)",
        "風速(m/s)": "wind_speed(m/s)",
        "降水量(mm)": "precipitation(mm)"
    })

    # 修正 24 點為隔天 00 點
    df["hour"] = pd.to_numeric(df["hour"], errors="coerce")
    df.loc[df["hour"] == 24, "hour"] = 0  # 先改成 0
    df["date"] = date
    # 對於原本是 24 點的那幾筆，日期要 +1 天
    df.loc[df["hour"] == 0, "date"] = df.loc[df["hour"] == 0, "date"] + pd.Timedelta(days=1)

    # 組合 datetime
    df["datetime"] = pd.to_datetime(df["date"].dt.strftime("%Y-%m-%d") + " " + df["hour"].astype(int).astype(str).str.zfill(2) + ":00:00")

    # 新增額外欄位
    df["aqi"] = 72.0
    df["pm2.5"] = 27.0
    df["people_count"] = 1661

    # 保留需要的欄位
    df_new = df[[
        "datetime",
        "temperature (°C)",
        "humidity (%)",
        "wind_speed(m/s)",
        "precipitation(mm)",
        "aqi",
        "pm2.5",
        "people_count"
    ]]

    all_data.append(df_new)

# 合併所有檔案
final_df = pd.concat(all_data, ignore_index=True)
output_file = os.path.join(folder_path, "merged_weather_data.csv")
final_df.to_csv(output_file, index=False, encoding="utf-8-sig")

print(f"✅ 已完成轉換，共 {len(final_df)} 筆資料，輸出檔案：{output_file}")
