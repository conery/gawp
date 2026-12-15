#
# Definition of Linearize, the Geometry plugin that linearizes the germline
#

import logging

import geopandas as gp
import numpy as np
import pandas as pd
from shapely.geometry import Point

from .io import fetch_sheet
from .geometry import Geometry
from .plugin import Plugin


class Linearize(Geometry):

    fields = {
    }

    def __init__(self, section, **kwargs):
        Plugin.__init__(self, self.fields|Geometry.fields, kwargs)
        self.section = section
        self.linearized_frame = None


    def apply(self, points, segments):
        '''
        Compute distances from each point to each line segment, then find the minimum distance.
        '''
        # update the segments with equations for each line
        self.add_equations(segments)

        # add the index (the unique identifier for each data point) as a column named 'uid'
        positions = points.reset_index(names='uid')

        # create all combinations of points and segments
        product = gp.GeoDataFrame.join(positions, segments, how="cross")

        # compute the distance for each combination
        distances = self.compute_distances(product)

        # find the minimum distance, save info about where the distance was found
        merged = self.minimum_distance(distances, product)

        # append a column with the normalized locations
        self.add_normalized_locations(merged, segments)

        # all done, save the result for future plugins
        self.linearized_frame = merged.set_index('uid')

        return self.linearized_frame


    def add_equations(self, df):
        '''
        Add equations for slope and other info needed to compute the distance
        between foci and line segments

        Arguments:
            df: the frame to update
        '''
        df['A'] = ((df['tail'].y - df['head'].y) / (df['tail'].x - df['head'].x))
        df['C'] = df['head'].y - df['head'].x*df['A']
        df['length'] = Point.distance(df['head'], df['tail'])
        df['pathlen'] = np.cumulative_sum(df['length'], include_initial=True)[:-1]

    def compute_distances(self, df: gp.GeoDataFrame):
        '''
        Create a new frame that summarizes the distances between nuclei and line segments.  The
        columns in the new frame will be:
        * `uid`, unique identifiers for foci
        * `seg_name`, the name of the segment
        * `distance`, the distance from the nucleus to the segment
        * `intersection`, a string that identifies where the nucleus is closest (head, tail, middle of the segment)
        
        The function computes three distances for each cell/segment combination: the distance to the head of the
        segment, the distance to the tail, and the distance to the line connecting the two.  The shortest
        of these three is saved as the distance between the cell and the segment.

        Arguments:
        df: a GeoDataFrame that has the line segments and their equations

        Returns:
        a frame with the distance values
        '''
        logging.debug(f'geometry.linearize.apply')
        
        pos = gp.GeoDataFrame({
            'head': gp.GeoDataFrame.distance(df['point'],df['head']),
            'tail': gp.GeoDataFrame.distance(df['point'],df['tail']),
            'mid': gp.GeoDataFrame.distance(df['point'],df['segment']),
        })

        res = gp.GeoDataFrame({
            'uid': df['uid'],
            'seg_name': df['name'],
            'distance': pos.min(axis='columns'),
            'intersection': pos.idxmin(axis='columns')
        }).set_index(df.index)

        logging.info(f'  added distances to {len(res)} combinations')
        return res

    def minimum_distance(self, df: gp.GeoDataFrame, cpf: gp.GeoDataFrame):
        '''
        Form groups in the distance frame based on cell ID, and then find the row in 
        each group that has the shortest distance to a line segment.  Select rows from
        the cross product that have the shortest distances, compute the intersection 
        points, and add the distance from the start of the segment to the intersection point.

        Arguments:
            df: the data frame with all distance combinations
            cpf: the cross product frame

        Returns:
            a frame with one row per cell along with new columns for the distances
        '''

        # define a list of names of columns to include in the result frame
        output_cols = ['uid','seg_name','point','head','tail','orientation','distance','loc','pathlen','pathseg']

        # find the row number with the minimum distance for each cell
        locs = df.groupby('uid')[['distance']].idxmin()

        # make a temporary frame that has the rows from the combined frame, using the
        # locations computed above
        tdf = gp.GeoDataFrame(df.loc[locs.distance].join(cpf[['point','head','tail','orientation','A','C','pathlen']]))

        # separate the rows by intersection type; compute the perpendicular intersections
        # where the closest point is in the middle, or use one of the end points when the
        # closest point is the head or tail.
        mids = tdf[tdf['intersection']=='mid']
        xp = (mids.point.y - (-mids.point.x/mids.A) - mids.C) / (mids.A - (-1/mids.A))
        yp = (-xp/mids.A) + mids.point.y - (-mids.point.x/mids.A)
        mids['loc'] = [Point(xp.iloc[i],yp.iloc[i]) for i in range(len(mids))]

        heads = tdf[tdf['intersection']=='head']
        heads['loc'] = heads['head']

        tails = tdf[tdf['intersection']=='tail']
        tails['loc'] = tails['tail']

        # concatenate the three groups into a single frame and add a column
        # for the distance from the start of the segment to the intersection point
        res = pd.concat([mids,heads,tails]).set_geometry('loc')
        res['pathseg'] = gp.GeoDataFrame.distance(res['head'], res['loc'])
        
        logging.info(f'  minimium distances for {len(res)} cells')
        return res[output_cols]

    def add_normalized_locations(self, df: gp.GeoDataFrame, sf: pd.DataFrame):
        '''
        Add a new column to the data set that shows the total distance from the
        start of the germline to each intersection point, normalized by the total
        length of the germline.

        Argument:
            df: a data frame with intersection columns
            sf: the frame with line segments
        '''
        scale = np.sum(sf['length'])
        df['pathloc'] = (df['pathlen'] + df['pathseg']) / scale
        logging.info(f'  normalized paths for {len(df)} cells')

