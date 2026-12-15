#
#
# Geometry is a base class for the plugins that read positions and implement steps 
# of the linearization algorithm.
#

import logging

import geopandas as gp
import numpy as np
import pandas as pd
from shapely.geometry import Point

from .plugin import Plugin


class Geometry(Plugin):

    fields = {
        'sheet_name': 'Position',
        'category_column': 'Category',
        'x_coord': 'Position X',
        'y_coord': 'Position Y',
    }

    def __init__(self, section, **kwargs):
        super().__init__(self.fields,kwargs)
        self.section = section
        self.foci = None
        self.measurements = None
        self.linearize = None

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
            res = self.foci.position_frame
        if self.measurements:
            self.measurements.apply(xls)
            if self.foci is None:
                res = self.measurements.segment_frame
        if self.linearize:
            self.linearize.apply(self.foci.position_frame, self.measurements.segment_frame)
            res = self.linearize.linearized_frame

        return res

