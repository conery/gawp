#
#
# Plugin for geometry calculations.  Two classes are defined here:
#   GeoBase is the base class for the two kinds of geometry data (Foci and Measurements)
#   Geometry defines the plugin that has methods that implement steps of the linearization algorithm
#

import logging

import geopandas as gp
import numpy as np
import pandas as pd
from shapely.geometry import Point

from .plugin import Plugin

# class GeoBase(Plugin):
#     '''
#     Define fields found in all subclasses 
#     '''


#     def __init__(self, fields, kwargs):
#         '''
#         Combine the fields defined in the subclass with the fields defined
#         here to instantiate a subclass object.
#         '''
#         super().__init__(GeoBase.fields|fields, kwargs)
#         logging.debug(f'geobase {fields} {kwargs}')

class Geometry(Plugin):

    fields = {
        'sheet_name': 'Position',
        'category_column': 'Category',
        'x_coord': 'Position X',
        'y_coord': 'Position Y',
    }


    # def __init__(self, foci, measures, linearize):
    def __init__(self, section, **kwargs):
        super().__init__(self.fields,kwargs)
        self.section = section
        self.foci = None
        self.measurements = None
        self.linearize = None
        # self.position_frame = None
        # self.segment_frame = None
        # self.linearized_frame = None

    # def _config(self):
    #     return super().config()

    # config = property(Plugin.config)

    def apply(self, xls):
        '''
        Run all of the installed plugins in the Geometry group.        

        Arguments:
            xls: the spreadsheet file with a positions for foci and measurements

        Returns:
            a dataframe with columns based on installed plugins
        '''

        if self.foci:
            self.foci.apply(xls)
        if self.measurements:
            self.measurements.apply(xls)
        if self.linearize:
            self.linearize.apply(self.foci.position_frame, self.measurements.segment_frame)

        return self.linearize.linearized_frame if self.linearize else self.position_frame

