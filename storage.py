import model
from sqlalchemy import inspect
from sqlalchemy.orm import sessionmaker
from model import Satellite_h, Constellation_h, Error_h, Position_h
import time as tt


# to include in all functions

class Storage:

    def __init__(self,engine):
        self.data = []
        self.engine = engine
        self.Session = sessionmaker(bind=engine)
        self.session: None = self.Session()
        self.inspect = inspect

    def insert(self, data):
        self.data.append(model.ErrorAux(data, 0))

    def select(self):
        return self.data

    def existence(self, table_name):
        return inspect(self.engine).has_table(table_name)

    def add(self,element):
        self.session.add(element)
    def delete(self,element):
        self.session.delete(element)

    def delete_all(self):
        """Borra todo lo monitorizado: estado actual e histórico de cada tabla."""
        for table in (
            model.Position, model.Position_h,
            model.Satellite, model.Satellite_h,
            model.Constellation, model.Constellation_h,
            model.Error, model.Error_h,
        ):
            self.session.query(table).delete()
        self.session.commit()

    def element_existence(self,table):
        self.session.query(table).first()

    def data_cleaner(self):
        # Time for database-deletion
        delete_time = 3600

        # Removing the not-up to date satellites
        overdone_sats = self.session.query(Satellite_h).filter((Satellite_h.time_of_message + delete_time)< tt.time()).all()
        overdone_positions = self.session.query(Position_h).filter((Position_h.time_of_message + delete_time)< tt.time()).all()
        overdone_constellations = self.session.query(Constellation_h).filter((Constellation_h.time_of_message + delete_time)< tt.time()).all() 
        overdone_errors =  self.session.query(Error_h).filter((Error_h.time_of_message + delete_time)< tt.time()).all()

        if overdone_sats:
            for overdone_sat in overdone_sats: 
                self.session.delete(overdone_sat)

        if overdone_positions:
            for overdone_position in overdone_positions: 
                self.session.delete(overdone_position)

        if overdone_constellations:
            for overdone_constellation in overdone_constellations: 
                self.session.delete(overdone_constellation)

        if overdone_errors:
            for overdone_error in overdone_errors: 
                self.session.delete(overdone_error)









