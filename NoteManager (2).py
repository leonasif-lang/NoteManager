import wx
import wx.adv
import sqlite3
import os

conexion = sqlite3.connect("notas.db")
cursor = conexion.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS notas(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT,
    contenido TEXT,
    fecha TEXT
)
""")
conexion.commit()


class GestorNotas(wx.Frame):

    def __init__(self):
        super().__init__(None, title="NoteManager 3.0", size=(1000, 700))

        self.crear_menu()

        panel = wx.Panel(self)

        panel.SetBackgroundColour(wx.Colour(45, 45, 48))

        titulo_app = wx.StaticText(panel, label="GESTOR DE NOTAS")
        titulo_app.SetForegroundColour(wx.WHITE)
        titulo_app.SetFont(wx.Font(18, wx.FONTFAMILY_DEFAULT,
                                   wx.FONTSTYLE_NORMAL,
                                   wx.FONTWEIGHT_BOLD))

        lbl_titulo = wx.StaticText(panel, label="Título:")
        lbl_titulo.SetForegroundColour(wx.WHITE)

        self.txt_titulo = wx.TextCtrl(panel)

        lbl_contenido = wx.StaticText(panel, label="Contenido:")
        lbl_contenido.SetForegroundColour(wx.WHITE)

        self.txt_contenido = wx.TextCtrl(
            panel,
            style=wx.TE_MULTILINE,
            size=(-1, 180)
        )

        lbl_fecha = wx.StaticText(panel, label="Fecha:")
        lbl_fecha.SetForegroundColour(wx.WHITE)

        self.txt_fecha = wx.adv.DatePickerCtrl(
            panel,
            style=wx.adv.DP_DROPDOWN | wx.adv.DP_SHOWCENTURY,
            size=(130, 30)
        )

        btn_guardar = wx.Button(panel, label="GUARDAR")
        btn_eliminar = wx.Button(panel, label="ELIMINAR")
        btn_nueva = wx.Button(panel, label="NOTA NUEVA")

        btn_guardar.Bind(wx.EVT_BUTTON, self.guardar_nota)
        btn_eliminar.Bind(wx.EVT_BUTTON, self.eliminar_nota)
        btn_nueva.Bind(wx.EVT_BUTTON, self.nueva_nota)

        self.lista = wx.ListCtrl(
            panel,
            style=wx.LC_REPORT | wx.BORDER_SUNKEN
        )

        self.lista.InsertColumn(0, "ID", width=60)
        self.lista.InsertColumn(1, "Título", width=200)
        self.lista.InsertColumn(2, "Contenido", width=500)
        self.lista.InsertColumn(3, "Fecha", width=120)

        self.lista.Bind(
            wx.EVT_LIST_ITEM_SELECTED,
            self.cargar_nota
        )

        vbox = wx.BoxSizer(wx.VERTICAL)

        vbox.Add(titulo_app, 0, wx.ALL | wx.CENTER, 15)

        grid = wx.FlexGridSizer(3, 2, 10, 10)
        grid.AddGrowableCol(1, 1)

        grid.Add(lbl_titulo)
        grid.Add(self.txt_titulo, 1, wx.EXPAND)

        grid.Add(lbl_contenido)
        grid.Add(self.txt_contenido, 1, wx.EXPAND)

        grid.Add(lbl_fecha)
        grid.Add(self.txt_fecha)

        vbox.Add(grid, 0, wx.ALL | wx.EXPAND, 15)

        hbox = wx.BoxSizer(wx.HORIZONTAL)
        hbox.Add(btn_guardar, 1, wx.RIGHT, 5)
        hbox.Add(btn_eliminar, 1, wx.RIGHT, 5)
        hbox.Add(btn_nueva, 1, wx.RIGHT, 5)

        vbox.Add(hbox, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, 15)
        vbox.Add(self.lista, 1, wx.ALL | wx.EXPAND, 15)

        panel.SetSizer(vbox)

        self.Centre()
        self.Show()
        self.mostrar_notas(None)

    def crear_menu(self):
        menubar = wx.MenuBar()
        menu_ayuda = wx.Menu()
        about = menu_ayuda.Append(wx.ID_ABOUT, "Acerca de")
        menubar.Append(menu_ayuda, "Ayuda")
        self.SetMenuBar(menubar)
        self.Bind(wx.EVT_MENU, self.mostrar_about, about)

    def mostrar_about(self, event):
        info = wx.adv.AboutDialogInfo()
        info.SetName("NoteManager")
        info.SetVersion("3.0")
        info.SetDescription(
            "Gestor de notas con SQLite."
        )
        info.SetCopyright("(C) Leonardo Nasif- Ezequiel Egea")
        wx.adv.AboutBox(info)

    def cargar_nota(self, event):
        fila = event.GetIndex()
        self.txt_titulo.SetValue(self.lista.GetItemText(fila, 1))
        self.txt_contenido.SetValue(self.lista.GetItemText(fila, 2))

    def guardar_nota(self, event):
        titulo = self.txt_titulo.GetValue().strip()
        contenido = self.txt_contenido.GetValue().strip()
        fecha = self.txt_fecha.GetValue().FormatISODate()

        if not titulo or not contenido:
            wx.MessageBox("Complete los campos.", "Error")
            return

        cursor.execute(
            "INSERT INTO notas(titulo,contenido,fecha) VALUES(?,?,?)",
            (titulo, contenido, fecha)
        )
        conexion.commit()

        self.txt_titulo.SetValue("")
        self.txt_contenido.SetValue("")

        self.mostrar_notas(None)

    def mostrar_notas(self, event):
        self.lista.DeleteAllItems()

        cursor.execute(
            "SELECT * FROM notas ORDER BY fecha DESC,id DESC"
        )

        for nota in cursor.fetchall():
            fila = self.lista.InsertItem(
                self.lista.GetItemCount(),
                str(nota[0])
            )
            self.lista.SetItem(fila, 1, nota[1])
            self.lista.SetItem(fila, 2, nota[2])
            self.lista.SetItem(fila, 3, nota[3])

    def eliminar_nota(self, event):
        fila = self.lista.GetFirstSelected()

        if fila == -1:
            return

        id_nota = self.lista.GetItemText(fila)

        cursor.execute(
            "DELETE FROM notas WHERE id=?",
            (id_nota,)
        )
        conexion.commit()

        self.mostrar_notas(None)

    def nueva_nota(self, event):
        self.txt_titulo.SetValue("")
        self.txt_contenido.SetValue("")

        seleccionado = self.lista.GetFirstSelected()
        if seleccionado != -1:
            self.lista.Select(seleccionado, False)

        self.txt_titulo.SetFocus()


class SplashFrame(wx.Frame):

    def __init__(self):
        super().__init__(
            None,
            style=wx.FRAME_NO_TASKBAR | wx.BORDER_NONE
        )

        panel = wx.Panel(self)

        ruta = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "splash.png"
        )

        sizer = wx.BoxSizer(wx.VERTICAL)

        if os.path.exists(ruta):
            imagen = wx.Image(ruta, wx.BITMAP_TYPE_PNG)
            if imagen.IsOk():
                imagen = imagen.Scale(600, 400, wx.IMAGE_QUALITY_HIGH)
                bitmap = wx.StaticBitmap(
                    panel,
                    bitmap=wx.Bitmap(imagen)
                )
                sizer.Add(bitmap, 1, wx.EXPAND)
            else:
                lbl = wx.StaticText(panel, label="[Imagen inválida]")
                sizer.Add(lbl, 1, wx.CENTER)
        else:
            lbl = wx.StaticText(
                panel,
                label="NoteManager 3.0\nCargando..."
            )
            lbl.SetFont(wx.Font(16, wx.FONTFAMILY_DEFAULT,
                                wx.FONTSTYLE_NORMAL,
                                wx.FONTWEIGHT_BOLD))
            sizer.Add(lbl, 1, wx.ALIGN_CENTER | wx.ALL, 40)

        panel.SetSizer(sizer)

        self.SetClientSize(600, 400)
        self.Centre()

        wx.CallLater(3000, self.abrir_programa)

    def abrir_programa(self):
        self.Hide()
        GestorNotas()
        self.Destroy()


app = wx.App(False)

splash = SplashFrame()
splash.Show()

app.MainLoop()
