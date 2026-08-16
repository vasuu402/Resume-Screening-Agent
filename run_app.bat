@echo off
echo Starting Resume Screening Agent...
echo.
echo The application will open in your browser automatically.
echo If it doesn't open, manually navigate to: http://localhost:8502
echo.
echo Press Ctrl+C to stop the application.
echo.
streamlit run app.py --server.port 8502 --server.headless true --browser.gatherUsageStats false
pause