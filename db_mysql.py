import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Raviteja@12",
        database="weather_ai_db"
    )
def insert_weather(city, temperature, humidity , wind_speed, weather_condition , alert):
    conn = get_connection()
    cur = conn.cursor()

    sql = """
          insert into weather_data (city, temperature, humidity, wind_speed, weather_condition,alert)
          values(%s, %s, %s, %s, %s, %s)"""
    cur.execute(sql, (city, temperature, humidity, wind_speed, weather_condition, alert))
    conn.commit()
    cur.close()
    conn.close()

def fetch_history(limit=20):
    conn=get_connection()
    cur=conn.cursor()

    cur.execute("""
        select id, city , temperature , humidity, wind_speed, weather_condition, alert, created_at
        from weather_data
        order by id desc
                limit %s
                """, (limit,))
    rows=cur.fetchall()
    cur.close()
    conn.close()
    return rows

