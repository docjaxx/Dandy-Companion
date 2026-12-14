"""Settings live in their own process. Closing this window leaves capture running."""
import os,sys,math,time
from Setup import home,base,choice
import devices,preferences,pyaudiowpatch as pa
import qtboot
from pages import Pages,tab
from PySide6.QtWidgets import QTabWidget
import options
from PySide6.QtWidgets import (QApplication,QWidget,QLabel,QPushButton,QCheckBox,
    QVBoxLayout,QHBoxLayout,QComboBox,QMessageBox,QFrame,QSizePolicy)
from PySide6.QtCore import Qt,QTimer,QRectF
from PySide6.QtGui import QIcon,QPixmap,QPainter,QColor
import numpy as np

class Switch(QCheckBox):
    def __init__(self,title):
        super().__init__()
        self.setFixedSize(48,28)
        self.setAccessibleName(title)
        self.setCursor(Qt.PointingHandCursor)
    def hitButton(self,pos): return self.rect().contains(pos)
    def paintEvent(self,e):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QColor('#fff5cd') if self.hasFocus() else Qt.NoPen)
        p.setBrush(QColor('#ffc455' if self.isChecked() else '#545a65'))
        p.drawRoundedRect(1,1,46,26,13,13)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor('#1c2026' if self.isChecked() else '#eeeeef'))
        p.drawEllipse(25 if self.isChecked() else 5,5,18,18)
        p.end()

class Meter(QWidget):
    value=0
    def paintEvent(self,event):
        p=QPainter(self)
        p.setPen(Qt.NoPen)
        for i in range(36):
            p.setBrush(QColor(('#6bdebb' if i<30 else '#ffc455') if i<self.value*36 else '#434852'))
            p.drawRoundedRect(QRectF(i*self.width()/36,1,self.width()/36-3,14),2,2)
        p.end()

def label(text,style=''):
    w=QLabel(text)
    w.setObjectName(style)
    w.setTextFormat(Qt.PlainText)
    return w
def row(layout):
    r=QHBoxLayout()
    r.setSpacing(12)
    layout.addLayout(r)
    return r
def card(layout):
    f=QFrame()
    f.setObjectName('card')
    v=QVBoxLayout(f)
    v.setContentsMargins(20,18,20,18)
    v.setSpacing(12)
    layout.addWidget(f)
    return v
class Panel(QWidget,Pages):
    make_card=staticmethod(card)
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Dandy Companion — Settings')
        self.setWindowIcon(QIcon(str(home/'OK.png')))
        self.setMinimumWidth(566)
        self.resize(556,520)
        self.setStyleSheet("""
        QTabWidget::pane { border:0; }
        QTabBar::tab {background:#22252c; color:#c1c7ce; padding:10px 15px; border-radius:7px; margin-right:3px; font-weight:600;}
        QTabBar::tab:selected {background:#463921; color:#ffd47e;}
        QTabBar::tab:hover {background:#414652;}
        QTableWidget,QPlainTextEdit,QLineEdit {background:#20232b; alternate-background-color:#242831; border:1px solid #414652; border-radius:8px; padding:6px; selection-background-color:#4a6178;selection-color:white;}
        QHeaderView::section {background:#313540; color:#e4e6ee; border:0; padding:7px; font-weight:600;}
        QProgressBar {border:0;background:#3b3e47;}
        QProgressBar::chunk {background:#6bdebb;}
        QWidget { color:#f4f5f8; background:#17191e; font:14px "Segoe UI"; }
        QFrame#card { background:#22252c; border:1px solid #363941; border-radius:16px; }
        QLabel,QCheckBox {background:transparent;}
        QLabel#title {font-size:23px;font-weight:700;}
        QLabel#heading {font-size:15px;font-weight:600;}
        QLabel#hint {color:#b5bdcb; font-size:13px;}
        QLabel#tag {color:#ffcb6b;font-size:12px;font-weight:600;}
        QLabel#key {border:1px solid #4b4e55; border-radius:6px; padding:4px 8px; font-weight:600;}
        QPushButton,QComboBox {border-radius:8px;border:1px solid #454a54;padding:8px 12px;background:#30343d;}
        QPushButton:hover {background:#414652;}
        QPushButton:focus,QComboBox:focus {border:1px solid #fac766;}
        QPushButton:disabled {color:#858991;}
        QPushButton#primary {background:#ffc455;color:#1a1b1e;font-weight:600;border:0;padding:10px 24px;}
        QPushButton#primary:hover {background:#ffd47e;}
        QComboBox {background:#191c22;padding:10px;}
        QComboBox QAbstractItemView {padding:5px;background:#252932;selection-background-color:#485466;selection-color:white;}
        """)
        v=QVBoxLayout(self)
        v.setContentsMargins(24,21,24,20)
        v.setSpacing(15)
        h=row(v)
        hand=label('')
        hand.setPixmap(QPixmap(str(home/'OK.png')).scaled(39,39,Qt.KeepAspectRatio,Qt.SmoothTransformation))
        h.addWidget(hand)
        h.addWidget(label('Dandy Companion','title'))
        h.addStretch()
        h.addWidget(label('v1.3','hint'))
        self.tabs=QTabWidget()
        self.tabs.setDocumentMode(False)
        self.tabs.setUsesScrollButtons(True)
        v.addWidget(self.tabs,1)
        main=tab(self.tabs,'Audio')
        a=card(main)
        h=row(a)
        h.addWidget(label('Desktop audio','heading'))
        h.addStretch()
        h.addWidget(label('WASAPI LOOPBACK','tag'))
        h=row(a)
        self.box=QComboBox()
        self.box.setAccessibleName('Playback device')
        self.box.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.box.setMinimumContentsLength(12)
        self.box.activated.connect(self.select)
        h.addWidget(self.box,1)
        self.refresh=QPushButton('Refresh')
        self.refresh.clicked.connect(self.reload)
        h.addWidget(self.refresh)
        self.details=label('','hint')
        self.details.setWordWrap(True)
        a.addWidget(self.details)
        h=row(a)
        self.test=QPushButton('Test audio')
        self.test.setMinimumWidth(108)
        self.test.clicked.connect(self.audio)
        h.addWidget(self.test)
        self.meter=Meter()
        self.meter.setFixedHeight(17)
        h.addWidget(self.meter,1)
        self.db=label('— dB','hint')
        self.db.setMinimumWidth(53)
        self.db.setAlignment(Qt.AlignRight|Qt.AlignVCenter)
        h.addWidget(self.db)
        self.info=label('Play audio, then test the signal for six seconds.','hint')
        self.info.setWordWrap(True)
        a.addWidget(self.info)
        b=card(main)
        self.start=self.option(b,'Start with Windows','Launch quietly in the system tray when you sign in.',preferences.registered(),self.startup)
        line=QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet('background:#3b3e47;')
        b.addWidget(line)
        self.paste=self.option(b,'Paste automatically','Turn off to copy transcripts to the clipboard only.',preferences.paste_enabled(),self.pasting)
        h=row(v)
        self.action=label('Hold','hint')
        self.keycap=label('','key')
        self.actionHint=label('','hint')
        for widget in (self.action,self.keycap,self.actionHint):h.addWidget(widget)
        self.build_pages()
        self.refresh_shortcut()
        self.watch=QTimer(self)
        self.watch.timeout.connect(self.check_shortcut)
        self.watch.start(800)
        h.addStretch()
        done=QPushButton('Done')
        done.setObjectName('primary')
        done.clicked.connect(self.close)
        h.addWidget(done)
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.stream=self.api=None
        self.reload()
        if preferences.registered() and not preferences.enabled():
            self.info.setText('Startup points to an older folder. Switch it off and back on to use this version.')
        self.adjustSize()
        self.resize(max(606,self.width()),max(594,self.height()))
    def check_shortcut(self):
        if options.hotkey()!=self.known_key:
            self.refresh_shortcut()
            self.keynote.setText('Active shortcut updated. '+options.shortcut(self.known_key))
    def option(self,v,title,sub,value,fn):
        h=row(v)
        text=QVBoxLayout()
        text.setSpacing(4)
        text.addWidget(label(title,'heading'))
        hint=label(sub,'hint')
        hint.setWordWrap(True)
        text.addWidget(hint)
        h.addLayout(text,1)
        sw=Switch(title)
        sw.setChecked(value)
        sw.clicked.connect(fn)
        h.addWidget(sw)
        return sw
    def startup(self,on):
        try:
            if preferences.registered()!=on: preferences.toggle()
            if preferences.registered()!=on: raise OSError('Could not change startup.')
        except Exception as e:
            self.start.setChecked(preferences.registered())
            QMessageBox.warning(self,'Start with Windows',str(e))
    def pasting(self,on):
        try: preferences.set_paste(on)
        except Exception as e:
            self.paste.setChecked(preferences.paste_enabled())
            QMessageBox.warning(self,'Automatic paste',str(e))
    def reload(self):
        self.box.clear()
        self.box.setPlaceholderText('Choose a playback device')
        self.test.setEnabled(False)
        self.info.setText('Play audio, then test the signal for six seconds.')
        self.details.setText('Choose an output to use for desktop dictation.')
        self.reset_meter()
        try:
            with pa.PyAudio() as api:
                outputs=sorted(devices.eligible(api),key=devices.rank)
                for d in outputs:
                    name=devices.label(d).replace(' [Loopback]','')
                    if sum(devices.label(x)==devices.label(d) for x in outputs)>1: name+=f"  (#{d['index']})"
                    self.box.addItem(name,d)
                self.box.setCurrentIndex(-1)
                if not outputs: self.details.setText('No outputs found. Connect a device and select Refresh.')
                elif choice.exists():
                    d=devices.selected(api,choice)
                    self.box.setCurrentIndex(next(i for i,x in enumerate(outputs) if d['index']==x['index']))
                    self.describe(d)
        except Exception as e: self.details.setText('Saved output unavailable. Choose another or refresh. '+str(e)[:100])
    def describe(self,d):
        self.test.setEnabled(True)
        self.box.setToolTip(devices.label(d))
        ch=int(d['maxInputChannels'])
        self.details.setText(f"{d['defaultSampleRate']/1000:g} kHz   ·   "+('Stereo' if ch==2 else f'{ch} channels')+'   ·   Saved for the next recording')
    def select(self,i):
        if i<0:return
        try:
            d=self.box.itemData(i)
            devices.save(choice,d)
            self.describe(d)
            self.info.setText('Play audio, then test the signal for six seconds.')
            self.reset_meter()
        except Exception as e:
            self.reload()
            QMessageBox.warning(self,'Playback device',str(e))
    def reset_meter(self):
        self.meter.value=0
        self.meter.update()
        self.db.setText('— dB')
    def audio(self):
        if self.stream is not None:
            self.stop('Test stopped.')
            return
        try:
            self.api=pa.PyAudio()
            d=devices.selected(self.api,choice)
            self.peak=self.high=0.
            def callback(data,n,t,flags):
                if data: self.peak=max(self.peak,float(np.abs(np.frombuffer(data,'<f4')).max()))
                return None,pa.paContinue
            self.stream=devices.capture(self.api,pa,d,callback)
            self.deadline=time.monotonic()+6
            self.box.setEnabled(False)
            self.refresh.setEnabled(False)
            self.test.setText('Stop test')
            self.timer.start(60)
        except Exception as e: self.stop('Test failed. '+str(e)[:130])
    def tick(self):
        peak,self.peak=self.peak,0.
        self.high=max(self.high,peak)
        db=20*math.log10(max(1e-5,peak))
        self.meter.value=max(0,min(1,(db+60)/60))
        self.meter.update()
        self.db.setText(f'{db:.0f} dB' if peak else '— dB')
        left=self.deadline-time.monotonic()
        self.info.setText(f'Testing playback…  {max(0,left):.1f} s remaining')
        if left<=0:
            self.stop(f'Signal detected. Peak level {20*math.log10(self.high):.1f} dBFS.' if self.high>.0005 else 'No signal. Play a video through this output and try again.')
    def stop(self,message):
        self.timer.stop()
        try:
            if self.stream is not None:self.stream.close()
        finally:
            if self.api is not None:self.api.terminate()
            self.api=self.stream=None
        self.test.setText('Test audio')
        self.box.setEnabled(True)
        self.refresh.setEnabled(True)
        self.info.setText(message)
        self.reset_meter()
    def closeEvent(self,event):
        if not self.allow_close():
            event.ignore()
            return
        self.stop('')
        event.accept()
if __name__=='__main__':
    app=QApplication(sys.argv[:1])
    app.setStyle('Fusion')
    panel=Panel()
    panel.show()
    sys.exit(app.exec())
