#
# Definition of Measurements, the Geometry subclass for positions of measurement points
#

import logging

import geopandas as gp
import numpy as np
import pandas as pd
from shapely.geometry import Point, LineString

from .io import fetch_sheet
from .geometry import Geometry
from .plugin import Plugin

class Measurements(Geometry):

    fields = {
        'category': 'MeasurementPoint',
        'index': 'Name',
    }

    def __init__(self, section, **kwargs):
        Plugin.__init__(self, self.fields|Geometry.fields, kwargs)
        self.section = section
        self.all_columns = None
        self.measurements_frame = None
        self.segment_frame = None
    
    def apply(self, xls):
        '''
        Extract the measurement locations from the Position sheet.

        Arguments:
            xls: an ExcelFile object
        
        Returns:
            a GeoDataFrame containing unique IDs for each measurement point and a Point object with the
            x and y coordinates of the measurement.
        '''
        logging.debug(f'geometry.measurements.apply')

        pf = fetch_sheet(
            f = xls,
            name = self.sheet_name,
            filter = [self.category_column, self.category]
        )
        self.all_columns = pf
        pf.index = range(len(pf))
        self.measurements_frame = self.create_measurements(pf)
        self.segment_frame = self.create_segments(self.measurements_frame)
        return self.segment_frame

    def create_measurements(self, df):
        res = gp.GeoDataFrame({
            'name': df[self.index],
            'point': [Point(df.loc[i][self.x_coord], df.loc[i][self.y_coord]) for i in range(len(df))]
        }).set_geometry('point') 

        return res

    def create_segments(self, pf):
        '''
        Iterate over the measurement points to create line segments connecting
        the points.  The results are returned as a data frame

        Arguments:
            pf: a frame containing measurement points

        Returns:
            a GeoDataFrame with line segments connecing adjacent points
        '''

        def orientation(sp, ep):
            'Helper function, determines orientation of line from sp to ep'
            if ep.x > sp.x:
                res = 'NE' if ep.y > sp.y else 'SE'
            else:
                res = 'NW' if ep.y > sp.y else 'SW'
            return res

        df = gp.GeoDataFrame({
            'name': [pf.loc[i]['name'] + pf.loc[i+1]['name'] for i in range(len(pf)-1)],
            'head': [pf['point'].loc[i] for i in range(len(pf)-1)],
            'tail': [pf['point'].loc[i+1] for i in range(len(pf)-1)],
        }).set_geometry('head').set_geometry('tail')

        df['segment'] = [LineString([df['head'][i],df['tail'][i]]) for i in range(len(df))]
        df['orientation'] = [orientation(df['head'][i],df['tail'][i]) for i in range(len(df))]
        return df.set_geometry('segment')
