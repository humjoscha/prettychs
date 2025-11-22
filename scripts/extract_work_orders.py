import os
import pandas as pd
import re

folder_path = 'Handyman'
service_rows = []
service_catalog = {}

def clean_service_name(item, summary):
    return f"{item.strip()} | {summary.strip()}"

for filename in os.listdir(folder_path):
    if filename.endswith('.xlsx') and not filename.startswith('~$'):
        file_path = os.path.join(folder_path, filename)
        try:
            df = pd.read_excel(file_path, sheet_name=None, engine='openpyxl')
        except Exception as e:
            print(f"⚠️ Skipping {filename}: {e}")
            continue

        for sheet in df.values():
            sheet = sheet.dropna(how='all')
            wo_id = filename.split('_')[0]  # e.g., WO-165913-2910
            address = ''
            due_date = ''

            # 🔍 Find header row within first 5 rows
            header_row_index = None
            for i in range(min(5, len(sheet))):
                row = sheet.iloc[i]
                if all(col in row.values for col in ['Room', 'Item', 'Summary', 'Quantity', 'Price']):
                    header_row_index = i
                    break

            if header_row_index is None:
                print(f"⚠️ No valid header found in {filename}")
                continue

            # ✅ Rebuild DataFrame from header row down
            sheet.columns = sheet.iloc[header_row_index]
            sheet = sheet.iloc[header_row_index + 1:].reset_index(drop=True)

            for _, row in sheet.iterrows():
                if '|' in str(row.get('Item', '')):
                    item = row.get('Item', '')
                    summary = row.get('Summary', '')
                    quantity = row.get('Quantity', '')
                    price = row.get('Price', '')

                    service_name = clean_service_name(item, summary)

                    service_rows.append({
                        'WO_ID': wo_id,
                        'Service': service_name,
                        'Quantity': quantity,
                        'Price': price
                    })

                    # 📊 Build service catalog
                    if service_name not in service_catalog:
                        service_catalog[service_name] = {'count': 0, 'total_price': 0.0}
                    service_catalog[service_name]['count'] += 1
                    try:
                        service_catalog[service_name]['total_price'] += float(price)
                    except:
                        pass

# 💾 Save work_order_services.csv
pd.DataFrame(service_rows).to_csv('work_order_services.csv', index=False)

# 💾 Save service_catalog.csv
catalog_rows = []
for service, stats in service_catalog.items():
    avg_price = stats['total_price'] / stats['count'] if stats['count'] else 0
    catalog_rows.append({
        'Service': service,
        'Frequency': stats['count'],
        'Total Price': round(stats['total_price'], 2),
        'Average Price': round(avg_price, 2)
    })

pd.DataFrame(catalog_rows).to_csv('service_catalog.csv', index=False)

print("✅ Extraction complete. CSVs saved.")