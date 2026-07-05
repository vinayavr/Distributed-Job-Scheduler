from eralchemy2 import render_er

from app.database.base import Base
from app.models import *

render_er(Base, "ER_Diagram.png")

print("ER Diagram generated successfully!")