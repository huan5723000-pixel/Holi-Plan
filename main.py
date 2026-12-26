from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
import secrets
import os
import datetime
from sqlalchemy import Integer, String, Text, ForeignKey
from typing import List
from flask_migrate import Migrate

secret_key = secrets.token_hex(16)

app = Flask(__name__)
app.config['SECRET_KEY'] = secret_key
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DB_URI",
    "sqlite:///holidays.db"
) #where the db is

#The db model
class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
db.init_app(app)

migrate = Migrate(app, db)
#will create an alembic table : keep track of updates

#Ancestor
class Holidays(db.Model):
    __tablename__ = "holidays_table"
    id : Mapped[int] = db.Column(Integer, primary_key=True)
    title : Mapped[str] = db.Column(String(100), nullable=False)
    dates: Mapped[datetime.date] = mapped_column(db.Date)#set from dt-module to it in db
    #mapped_column:	Defines the actual db column and its properties.

    transport : Mapped[List['Travel']] = relationship(back_populates="holiday_parent")#@@@@take note of name (linked by name)
    accommodation : Mapped[List['Accommodation']] = relationship(back_populates="holiday_parent")
    food : Mapped[List['Foods']] = relationship(back_populates="holiday_parent")
    activities : Mapped[List['Activities']] = relationship(back_populates="holiday_parent")


#parents
class Travel(db.Model):
    __tablename__ = "travels_table"
    id: Mapped[int] = db.Column(db.Integer, primary_key=True)
    method : Mapped[str] = db.Column(db.String(100), nullable=True)
    total_price : Mapped[float] = db.Column(db.Float, nullable=True)

    holidays_id: Mapped[int] = mapped_column(Integer, ForeignKey("holidays_table.id"))
    holiday_parent :Mapped['Holidays'] = relationship(back_populates='transport') #@@@@take note of name (linked by name)

    flights: Mapped[List['Flights']] = relationship(back_populates="travel_parent")
    public_transport: Mapped[List['PublicTransports']] = relationship(back_populates="travel_parent")
    other : Mapped[List['Other']] = relationship(back_populates="travel_parent")

#children
class Flights(db.Model):
    __tablename__ = "flights_table"
    id: Mapped[int] = db.Column(db.Integer, primary_key=True)
    dates: Mapped[datetime.date] = mapped_column(db.Date)
    destination: Mapped[str] = db.Column(db.String(150), nullable=True)
    price_pp: Mapped[float] = db.Column(db.Float, nullable=True)
    total_price: Mapped[float] = db.Column(db.Float, nullable=True)

    travel_id: Mapped[int] = mapped_column(Integer, ForeignKey("travels_table.id"))
    travel_parent: Mapped['Travel'] = relationship(back_populates='flights')

class PublicTransports(db.Model):
    id: Mapped[int] = db.Column(db.Integer, primary_key=True)
    dates: Mapped[datetime.date] = mapped_column(db.Date)
    destination: Mapped[str] = db.Column(db.String(150), nullable=True)
    price_pp: Mapped[float] = db.Column(db.Float, nullable=True)
    total_price: Mapped[float] = db.Column(db.Float, nullable=True)

    travel_id: Mapped[int] = mapped_column(Integer, ForeignKey("travels_table.id"))
    travel_parent: Mapped['Travel'] = relationship(back_populates='public_transport')

class Other(db.Model):
    id: Mapped[int] = db.Column(db.Integer, primary_key=True)
    name: Mapped[str] = db.Column(db.String(100), nullable=True)
    dates: Mapped[datetime.date] = mapped_column(db.Date)
    destination: Mapped[str] = db.Column(db.String(150), nullable=True)
    price_pp: Mapped[float] = db.Column(db.Float, nullable=True)
    total_price: Mapped[float] = db.Column(db.Float, nullable=True)

    travel_id: Mapped[int] = mapped_column(Integer, ForeignKey("travels_table.id"))
    travel_parent: Mapped['Travel'] = relationship(back_populates='other')

class Accommodation(db.Model):
    __tablename__ = "accommodations_table"
    id: Mapped[int] = db.Column(db.Integer, primary_key=True)
    dates: Mapped[datetime.date] = mapped_column(db.Date)
    destination: Mapped[str] = db.Column(db.String(150), nullable=True)
    price_pp: Mapped[float] = db.Column(db.Float, nullable=True)
    total_price: Mapped[float] = db.Column(db.Float, nullable=True)

    holidays_id: Mapped[int] = mapped_column(Integer, ForeignKey("holidays_table.id"))
    holiday_parent: Mapped['Holidays'] = relationship(back_populates='accommodation')


class Foods(db.Model):
    __tablename__ = "foods_table"
    id: Mapped[int] = db.Column(db.Integer, primary_key=True)
    what_for : Mapped[str] = db.Column(db.String(100), nullable=True)
    price_pp: Mapped[float] = db.Column(db.Float, nullable=True)
    total_price: Mapped[float] = db.Column(db.Float, nullable=True)

    holidays_id: Mapped[int] = mapped_column(Integer, ForeignKey("holidays_table.id"))
    holiday_parent: Mapped['Holidays'] = relationship(back_populates='food')


class Activities(db.Model):
    __tablename__ = "activities_table"
    id: Mapped[int] = db.Column(db.Integer, primary_key=True)
    activity : Mapped[str] = db.Column(db.String(100), nullable=True)
    price_pp: Mapped[float] = db.Column(db.Float, nullable=True)
    total_price: Mapped[float] = db.Column(db.Float, nullable=True)

    holidays_id: Mapped[int] = mapped_column(Integer, ForeignKey("holidays_table.id"))
    holiday_parent: Mapped['Holidays'] = relationship(back_populates='activities')

with app.app_context():
    db.create_all()
