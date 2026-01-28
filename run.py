#!/usr/bin/env python3
"""
ShavtsApp - Military Duty Roster Scheduler
Entry point for the application.
"""

import os
from backend.app import create_app

app = create_app(os.environ.get('FLASK_ENV', 'development'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
