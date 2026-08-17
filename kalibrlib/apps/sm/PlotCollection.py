# import wxversion
# wxversion.ensureMinimal('2.8')

import matplotlib as mpl
import collections

try:
    import wx
except ModuleNotFoundError:
    class _WxUnavailable:
        Panel = object

    wx = _WxUnavailable()

class PlotCollection:
    def __init__(self, window_name="", window_size=(800,600)):
        """
        This class places matplot figures in tabs on a wx window
        (make sure to use unique figure ids between different PlotCollection instances 
         or wxwidget may segfault)
         e.g. usage:  
              from sm import PlotCollection
              import pylab as pl
        
              #create the plot as usual
              fig1=pl.figure()
              pl.plot([1,2],[2,3])
              fig2=pl.figure()
              pl.plot([3,1],[4,5])
          
              #add to collection
              plotter = PlotCollection.PlotCollection("My window name")
              plotter.add_figure("My plot1 name", fig1)
              plotter.add_figure("My plot2 name", fig2)
          
              #show collection
              plotter.show()
        """
        self.frame_name = window_name
        self.window_size = window_size
        self.figureList = collections.OrderedDict()
    
    def add_figure(self, tabname, fig):
        """
        Add a matplotlib figure to the collection
        """
        self.figureList[tabname] = fig
        
    def delete_figure(self, name):
        """
        Delete a figure from the collection given the tab name.
        """
        self.figureList.pop(name, None)
    
    def show(self):
        """
        Show the window on screen
        """
        if len(list(self.figureList.keys())) == 0:
            return
        global wx
        import wx
        import wx.aui
        from matplotlib.backends.backend_wxagg import FigureCanvasWxAgg as Canvas
        from matplotlib.backends.backend_wx import NavigationToolbar2Wx as Toolbar

        app = wx.App()
        frame = wx.Frame(None,-1,self.frame_name, size=self.window_size)
        plotter = self.PlotNotebook(frame, Canvas, Toolbar)
        for name in list(self.figureList.keys()):
            plotter.add(name, self.figureList[name])
        frame.Show()
        app.MainLoop()
        
    class Plot(wx.Panel):
        def __init__(self, parent, fig, canvas_class, toolbar_class, id = -1, dpi = None, **kwargs):
            wx.Panel.__init__(self, parent, id=id, **kwargs)
            fig.set_figheight(2)
            fig.set_figwidth(2)
            self.canvas = canvas_class(self, -1, fig)
            self.toolbar = toolbar_class(self.canvas)
            self.toolbar.Realize()
    
            sizer = wx.BoxSizer(wx.VERTICAL)
            sizer.Add(self.canvas,1,wx.EXPAND)
            sizer.Add(self.toolbar, 0 , wx.LEFT | wx.EXPAND)
            self.SetSizer(sizer)
    
    class PlotNotebook(wx.Panel):
        def __init__(self, parent, canvas_class, toolbar_class, id = -1):
            wx.Panel.__init__(self, parent, id=id)
            self.nb = wx.aui.AuiNotebook(self)
            self.canvas_class = canvas_class
            self.toolbar_class = toolbar_class
            sizer = wx.BoxSizer()
            sizer.Add(self.nb, 1, wx.EXPAND)
            self.SetSizer(sizer)
    
        def add(self,name, fig):
           page = PlotCollection.Plot(self.nb, fig, self.canvas_class, self.toolbar_class)
           self.nb.AddPage(page,name)
