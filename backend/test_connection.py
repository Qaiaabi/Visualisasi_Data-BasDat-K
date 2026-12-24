import requests
from app.config import SUPABASE_URL, SUPABASE_KEY

try:
    response = requests.get(
        f"{SUPABASE_URL}/rest/v1/",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}"
        },
        timeout=15
    )

    if response.status_code == 404:
        print("Server Supabase berhasil dijangkau.")
        print("Endpoint root tidak menyediakan resource.")
    elif response.status_code == 200:
        print("SUCCESS: Supabase berhasil dihubungi!")
    elif response.status_code in (401, 403):
        print("AUTH ERROR: Periksa API Key atau izin akses.")
        print(response.text)
    else:
        print("HTTP STATUS:", response.status_code)
        print(response.text)

except requests.RequestException as error:
    print("CONNECTION ERROR:", error)