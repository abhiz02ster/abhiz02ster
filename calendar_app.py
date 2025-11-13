
from flask import Flask, render_template_string, request, redirect, url_for, send_file
import pandas as pd
import io

app = Flask(__name__)

# --- Data ---
def create_calendar_data():
    india_holidays = {
        "2026-01-26": "Republic Day",
        "2026-03-04": "Holi",
        "2026-03-21": "Ramzan Id (Tentative Date)",
        "2026-03-26": "Rama Navami",
        "2026-03-31": "Mahavir Jayanti",
        "2026-04-03": "Good Friday",
        "2026-05-01": "Buddha Purnima",
        "2026-05-27": "Bakrid (Tentative Date)",
        "2026-06-26": "Muharram/Ashura (Tentative Date)",
        "2026-08-15": "Independence Day",
        "2026-08-26": "Milad un-Nabi (Tentative Date)",
        "2026-09-04": "Janmashtami",
        "2026-10-02": "Mahatma Gandhi Jayanti",
        "2026-10-20": "Dussehra",
        "2026-11-08": "Diwali/Deepavali",
        "2026-11-24": "Guru Nanak Jayanti",
        "2026-12-25": "Christmas",
    }

    usa_holidays = {
        "2026-01-01": "New Year's Day",
        "2026-01-19": "Martin Luther King, Jr. Day",
        "2026-02-16": "Washington's Birthday",
        "2026-05-25": "Memorial Day",
        "2026-06-19": "Juneteenth National Independence Day",
        "2026-07-03": "Independence Day",
        "2026-09-07": "Labor Day",
        "2026-10-12": "Columbus Day",
        "2026-11-11": "Veterans Day",
        "2026-11-26": "Thanksgiving Day",
        "2026-12-25": "Christmas Day",
    }

    dates_2026 = pd.to_datetime(pd.date_range(start="2026-01-01", end="2026-12-31"))
    calendar_df = pd.DataFrame({"Date": dates_2026})
    calendar_df["Day"] = calendar_df["Date"].dt.day_name()
    calendar_df["Holiday"] = ""
    calendar_df["Country"] = ""
    calendar_df["Activity"] = ""
    # Using .loc for safer assignment
    for date, holiday in india_holidays.items():
        calendar_df.loc[calendar_df['Date'] == pd.to_datetime(date), ['Holiday', 'Country']] = [holiday, 'India']

    for date, holiday in usa_holidays.items():
        calendar_df.loc[calendar_df['Date'] == pd.to_datetime(date), ['Holiday', 'Country']] = [holiday, 'USA']

    return calendar_df

calendar_df = create_calendar_data()

# --- Template ---
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>2026 Calendar</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; margin: 2em; background-color: #f8f9fa; color: #212529; }
        h1 { text-align: center; color: #343a40; }
        .container { max-width: 1400px; margin: auto; background: white; padding: 2em; box-shadow: 0 4px 8px rgba(0,0,0,0.05); border-radius: 12px; }
        .export-btn { display: block; width: 180px; margin: 2em auto; padding: 12px 20px; background-color: #28a745; color: white; text-align: center; text-decoration: none; border-radius: 8px; font-size: 16px; font-weight: 500; transition: background-color 0.3s; }
        .export-btn:hover { background-color: #218838; }
        table { width: 100%; border-collapse: collapse; margin-top: 1.5em; }
        th, td { padding: 15px; border: 1px solid #dee2e6; text-align: left; }
        th { background-color: #f8f9fa; font-weight: 600; }
        tr:nth-child(even) { background-color: #f8f9fa; }
        .holiday { background-color: #fff3cd; }
        .activity-form input[type=text] { width: calc(100% - 70px); padding: 10px; border: 1px solid #ced4da; border-radius: 4px; transition: border-color 0.15s ease-in-out, box-shadow 0.15s ease-in-out; }
        .activity-form input[type=text]:focus { border-color: #80bdff; outline: 0; box-shadow: 0 0 0 0.2rem rgba(0,123,255,.25); }
        .activity-form .btn-save { padding: 10px 15px; background-color: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; transition: background-color 0.3s; }
        .activity-form .btn-save:hover { background-color: #0056b3; }
    </style>
</head>
<body>
    <div class="container">
        <h1>2026 Calendar</h1>
        <a href="/export" class="export-btn">Export to Excel</a>
        <table>
            <thead>
                <tr>
                    <th>Date</th>
                    <th>Day</th>
                    <th>Holiday</th>
                    <th>Country</th>
                    <th>Activity</th>
                    <th>Update</th>
                </tr>
            </thead>
            <tbody>
                {% for _, row in calendar_data.iterrows() %}
                <tr class="{{ 'holiday' if row.Holiday else '' }}">
                    <td>{{ row.Date.strftime('%Y-%m-%d') }}</td>
                    <td>{{ row.Day }}</td>
                    <td>{{ row.Holiday }}</td>
                    <td>{{ row.Country }}</td>
                    <td>{{ row.Activity }}</td>
                    <td>
                        <form action="/update" method="post" class="activity-form">
                            <input type="hidden" name="date" value="{{ row.Date.strftime('%Y-%m-%d') }}">
                            <input type="text" name="activity" placeholder="Add/Update Activity" value="{{ row.Activity if row.Activity else '' }}">
                            <input type="submit" value="Save" class="btn-save">
                        </form>
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
</body>
</html>
'''

# --- Routes ---
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, calendar_data=calendar_df)

@app.route('/update', methods=['POST'])
def update():
    date_str = request.form['date']
    activity = request.form['activity']
    date = pd.to_datetime(date_str)
    calendar_df.loc[calendar_df['Date'] == date, 'Activity'] = activity
    return redirect(url_for('index'))

@app.route('/export')
def export():
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        calendar_df.to_excel(writer, index=False, sheet_name='2026_Calendar')
    output.seek(0)
    return send_file(output, download_name="calendar_2026.xlsx", as_attachment=True)

if __name__ == '__main__':
    # For production, use a proper WSGI server instead of the development server.
    app.run(host='0.0.0.0', port=7231, debug=True)
