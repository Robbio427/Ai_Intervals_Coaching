#!/bin/bash

# AI Intervals Coach Web Server Management Script

case "$1" in
  start)
    echo "Starting AI Intervals Coach Web Server..."
    cd /Users/robertannen/ai-intervals-coach
    nohup python3 -m uvicorn ai_intervals_coach.web.app:app --host 0.0.0.0 --port 8000 > server.log 2>&1 &
    echo "Server started in background. PID: $!"
    echo "Access at: http://localhost:8000"
    ;;
  stop)
    echo "Stopping AI Intervals Coach Web Server..."
    pkill -f "uvicorn ai_intervals_coach.web.app:app"
    echo "Server stopped."
    ;;
  restart)
    echo "Restarting AI Intervals Coach Web Server..."
    pkill -f "uvicorn ai_intervals_coach.web.app:app"
    sleep 2
    cd /Users/robertannen/ai-intervals-coach
    nohup python3 -m uvicorn ai_intervals_coach.web.app:app --host 0.0.0.0 --port 8000 > server.log 2>&1 &
    echo "Server restarted. PID: $!"
    echo "Access at: http://localhost:8000"
    ;;
  status)
    if pgrep -f "uvicorn ai_intervals_coach.web.app:app" > /dev/null; then
      echo "AI Intervals Coach Web Server is RUNNING"
      echo "PID: $(pgrep -f 'uvicorn ai_intervals_coach.web.app:app')"
      echo "Access at: http://localhost:8000"
    else
      echo "AI Intervals Coach Web Server is NOT running"
    fi
    ;;
  logs)
    echo "Recent server logs:"
    tail -50 /Users/robertannen/ai-intervals-coach/server.log
    ;;
  *)
    echo "Usage: $0 {start|stop|restart|status|logs}"
    echo ""
    echo "Commands:"
    echo "  start   - Start the web server in background"
    echo "  stop    - Stop the web server"
    echo "  restart - Stop and start the web server"
    echo "  status  - Check if server is running"
    echo "  logs    - Show recent server logs"
    echo ""
    echo "After starting, access at: http://localhost:8000"
    exit 1
    ;;
esac

exit 0
