"""Click-through waveform. Shared memory contains only phase, elapsed time and level."""
import qtboot,sys,time,mmap,struct,math
from PySide6.QtWidgets import QApplication,QWidget
from PySide6.QtCore import Qt,QTimer,QRectF
from PySide6.QtGui import QPainter,QColor,QFont,QCursor
class Badge(QWidget):
    def __init__(self):
        super().__init__(None,Qt.Tool|Qt.FramelessWindowHint|Qt.WindowStaysOnTopHint|Qt.WindowDoesNotAcceptFocus|Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(310,58)
        self.samples=[0.]*32
    def refresh(self,state,level,seconds):
        if state not in (1,2):
            self.hide()
            self.samples=[0.]*32
            return
        self.state,self.seconds=state,int(seconds)
        self.samples=self.samples[1:]+[min(1,max(0,(20*math.log10(max(1e-5,level))+55)/52))]
        if not self.isVisible():
            scr=QApplication.screenAt(QCursor.pos()) or QApplication.primaryScreen()
            rect=scr.availableGeometry()
            self.move(rect.center().x()-155,rect.bottom()-94)
            self.show()
        self.update()
    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QColor('#494d56'))
        p.setBrush(QColor('#191c23'))
        p.drawRoundedRect(1,1,308,56,25,25)
        p.setPen(Qt.NoPen)
        on=self.state==1
        p.setBrush(QColor('#ff6372' if on else '#ffc455'))
        p.drawEllipse(19,23,12,12)
        p.setPen(QColor('#f4f6f8'))
        p.setFont(QFont('Segoe UI',10,600))
        p.drawText(42,34,'Recording' if on else 'Transcribing')
        p.drawText(249,34,'%02d:%02d'%divmod(self.seconds,60))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor('#70dfbe' if on else '#ffc455'))
        for i,x in enumerate(self.samples):
            h=3+27*x if on else 4+10*(1+math.sin(i*.42-time.monotonic()*6))
            p.drawRoundedRect(QRectF(141+i*3.05,29-h/2,2.1,h),1,1)
        p.end()
if __name__=='__main__':
    import ctypes as c
    K=c.WinDLL('kernel32')
    K.OpenProcess.restype=c.c_void_p
    parent=K.OpenProcess(0x100000,0,int(sys.argv[2]))
    if not parent:sys.exit()
    buf=mmap.mmap(-1,32,tagname='Local\\DandyWave'+sys.argv[2])
    app=QApplication(sys.argv[:1])
    app.setQuitOnLastWindowClosed(False)
    badge=Badge()
    def step():
        if K.WaitForSingleObject(c.c_void_p(parent),0)!=258:
            app.quit()
            return
        badge.refresh(*struct.unpack('=iff',buf[:12]))
    timer=QTimer()
    timer.timeout.connect(step)
    timer.start(48)
    sys.exit(app.exec())
