pip3 install requests python-dateutil pandas sqlalchemy pymysql streamlit plotly
python3 phase1_fetch.py
python3 phase2_clean_data.py
# Start MySQL first
brew services start mysql

# Run the script
python3 phase3_mysql.py
# Log into MySQL
mysql -u root -pNirmala1109@ earthquake_db

# Run all 30 queries
SOURCE phase4_mysql.sql;
# Start MySQL first (if not running)
brew services start mysql

# Run dashboard
streamlit run phase5_streamlitplotly.py
# 1. Start MySQL
brew services start mysql

# 2. Go to your project folder
cd ~/NIRMALA/mini\ project\ 1

