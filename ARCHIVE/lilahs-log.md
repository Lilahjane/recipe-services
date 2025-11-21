 D:/code/recipe-services/.venv/Scripts/python.exe scripts/smoke_test.py                                                                                                  
============================================================                                                                                                              
Recipe Services API Smoke Test
============================================================
Testing against: http://127.0.0.1:5000

=== Testing Health Check ===
Status: 200
Response: {
  "environment": "development",
  "service": "recipe-services",
  "status": "OK",
  "version": "1.0.0"
}
✓ Health check passed

=== Testing Index Endpoint ===
Status: 200
Service: Recipe Services API
Available endpoints: ['health', 'pipeline', 'scraper']
✓ Index endpoint passed

=== Testing Scrape Recipe (Error Case - No URL) ===
Status: 400
Response: {
  "error": "No URL provided"
}
✓ Scrape recipe error handling passed

=== Testing Bulk Scrape (Error Case - No URLs) ===
Status: 400
Response: {
  "error": "No URLs array provided"
}
✓ Bulk scrape error handling passed

=== Testing Format and Scrape (Error Case - No Text) ===
Status: 400
Response: {
  "error": "No text input provided"
}
✓ Format and scrape error handling passed

=== Testing Process Recipes (Error Case - No URLs) ===
Status: 400
Response: {
  "error": "No URLs provided"
}
✓ Process recipes error handling passed

=== Testing Save Recipes to DB (Error Case - No Pipeline Output) ===
Status: 400
Response: {
  "error": "No pipeline output provided"
}
✓ Save recipes to DB error handling passed

============================================================
Smoke Test Summary
✓ PASS: Health Check
✓ PASS: Index
✓ PASS: Scrape Recipe (Error)
✓ PASS: Bulk Scrape (Error)
✓ PASS: Format and Scrape (Error)
✓ PASS: Process Recipes (Error)
✓ PASS: Save Recipes to DB (Error)

Total: 7/7 tests passed
============================================================

   45 RAM: 14/31GB   245ms 
╭─  pwsh   1:33:43 PM | Thursday   D:  code  recipe-services 

 D:/code/recipe-services/.venv/Scripts/python.exe scripts/dev_server.py                                                                                                  
2025-11-13 13:32:59,567 - recipe_services - INFO - Starting Recipe Services Development Server...                                                                         
2025-11-13 13:32:59,567 - recipe_services - INFO - PYTHONPATH: ['D:\\code\\recipe-services', 'D:\\code\\recipe-services\\scripts', 'C:\\Python313\\python313.zip', 'C:\\Python313\\DLLs', 'C:\\Python313\\Lib', 'C:\\Python313', 'D:\\code\\recipe-services\\.venv', 'D:\\code\\recipe-services\\.venv\\Lib\\site-packages']
2025-11-13 13:32:59,568 - recipe_services - INFO - Creating Flask app (ENV: development)
2025-11-13 13:32:59,569 - recipe_services - INFO - Registered scraper routes (/api/scrape-recipe, /api/bulk-scrape)
2025-11-13 13:32:59,570 - recipe_services - INFO - Registered pipeline routes (/api/process-recipes)
2025-11-13 13:32:59,570 - recipe_services - INFO - Flask app created successfully
2025-11-13 13:32:59,570 - recipe_services - INFO - Server running on http://localhost:5000
2025-11-13 13:32:59,571 - recipe_services - INFO - Press CTRL+C to stop
 * Serving Flask app 'src.api.main'
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
 * Running on http://172.31.1.52:5000
Press CTRL+C to quit
 * Restarting with stat
2025-11-13 13:33:00,380 - recipe_services - INFO - Starting Recipe Services Development Server...
2025-11-13 13:33:00,380 - recipe_services - INFO - PYTHONPATH: ['D:\\code\\recipe-services', 'D:\\code\\recipe-services\\scripts', 'C:\\Python313\\python313.zip', 'C:\\Python313\\DLLs', 'C:\\Python313\\Lib', 'C:\\Python313', 'D:\\code\\recipe-services\\.venv', 'D:\\code\\recipe-services\\.venv\\Lib\\site-packages']
2025-11-13 13:33:00,380 - recipe_services - INFO - Creating Flask app (ENV: development)
2025-11-13 13:33:00,382 - recipe_services - INFO - Registered scraper routes (/api/scrape-recipe, /api/bulk-scrape)
2025-11-13 13:33:00,382 - recipe_services - INFO - Registered pipeline routes (/api/process-recipes)
2025-11-13 13:33:00,383 - recipe_services - INFO - Flask app created successfully
2025-11-13 13:33:00,383 - recipe_services - INFO - Server running on http://localhost:5000
2025-11-13 13:33:00,383 - recipe_services - INFO - Press CTRL+C to stop
 * Debugger is active!
 * Debugger PIN: 175-336-935
 * Detected change in 'D:\\code\\recipe-services\\scripts\\smoke_test.py', reloading
 * Restarting with stat
2025-11-13 13:33:26,417 - recipe_services - INFO - Starting Recipe Services Development Server...
2025-11-13 13:33:26,417 - recipe_services - INFO - PYTHONPATH: ['D:\\code\\recipe-services', 'D:\\code\\recipe-services\\scripts', 'C:\\Python313\\python313.zip', 'C:\\Python313\\DLLs', 'C:\\Python313\\Lib', 'C:\\Python313', 'D:\\code\\recipe-services\\.venv', 'D:\\code\\recipe-services\\.venv\\Lib\\site-packages']
2025-11-13 13:33:26,418 - recipe_services - INFO - Creating Flask app (ENV: development)
2025-11-13 13:33:26,419 - recipe_services - INFO - Registered scraper routes (/api/scrape-recipe, /api/bulk-scrape)
2025-11-13 13:33:26,420 - recipe_services - INFO - Registered pipeline routes (/api/process-recipes)
2025-11-13 13:33:26,420 - recipe_services - INFO - Flask app created successfully
2025-11-13 13:33:26,420 - recipe_services - INFO - Server running on http://localhost:5000
2025-11-13 13:33:26,420 - recipe_services - INFO - Press CTRL+C to stop
 * Debugger is active!
 * Debugger PIN: 175-336-935
 * Detected change in 'D:\\code\\recipe-services\\scripts\\smoke_test.py', reloading
 * Restarting with stat
2025-11-13 13:33:39,918 - recipe_services - INFO - Starting Recipe Services Development Server...
2025-11-13 13:33:39,919 - recipe_services - INFO - PYTHONPATH: ['D:\\code\\recipe-services', 'D:\\code\\recipe-services\\scripts', 'C:\\Python313\\python313.zip', 'C:\\Python313\\DLLs', 'C:\\Python313\\Lib', 'C:\\Python313', 'D:\\code\\recipe-services\\.venv', 'D:\\code\\recipe-services\\.venv\\Lib\\site-packages']
2025-11-13 13:33:39,920 - recipe_services - INFO - Creating Flask app (ENV: development)
2025-11-13 13:33:39,921 - recipe_services - INFO - Registered scraper routes (/api/scrape-recipe, /api/bulk-scrape)
 * Debugger PIN: 175-336-935
127.0.0.1 - - [13/Nov/2025 13:33:43] "GET /health HTTP/1.1" 200 -
127.0.0.1 - - [13/Nov/2025 13:33:43] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [13/Nov/2025 13:33:43] "POST /api/scrape-recipe HTTP/1.1" 400 -
127.0.0.1 - - [13/Nov/2025 13:33:43] "POST /api/bulk-scrape HTTP/1.1" 400 -
127.0.0.1 - - [13/Nov/2025 13:33:43] "POST /api/format-and-scrape HTTP/1.1" 400 -
127.0.0.1 - - [13/Nov/2025 13:33:43] "POST /api/process-recipes HTTP/1.1" 400 -
127.0.0.1 - - [13/Nov/2025 13:33:43] "POST /api/save-recipes-to-db HTTP/1.1" 400 -




