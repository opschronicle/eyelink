from flask_sqlalchemy import SQLAlchemy
from flask_security import Security
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
security = Security()
csrf = CSRFProtect()
