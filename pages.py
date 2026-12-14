from pathlib import Path
import os,time,threading
import options as opt
from Setup import model
from PySide6.QtCore import Qt,QThread,Signal
from PySide6.QtWidgets import (QApplication,QWidget,QHBoxLayout,QVBoxLayout,QLabel,QPushButton,
    QPlainTextEdit,QTableWidget,QTableWidgetItem,QHeaderView,QProgressBar,QComboBox,
    QMessageBox,QFileDialog,QAbstractItemView,QLineEdit)

def button(layout,title,fn,primary=False):
    b=QPushButton(title)
    if primary:b.setObjectName('primary')
    b.clicked.connect(fn)
    layout.addWidget(b)
    return b
def note(layout,text,style='hint'):
    b=QLabel(text)
    b.setWordWrap(True)
    b.setTextFormat(Qt.PlainText)
    b.setObjectName(style)
    layout.addWidget(b)
    return b
def row(layout):
    h=QHBoxLayout()
    h.setSpacing(10)
    layout.addLayout(h)
    return h
def tab(tabs,title):
    w=QWidget()
    v=QVBoxLayout(w)
    v.setContentsMargins(1,14,1,1)
    v.setSpacing(12)
    tabs.addTab(w,title)
    return v
def warning(w,e):
    QMessageBox.warning(w,'Dandy Companion',str(e))
def export(w,text):
    if not text:return
    path,_=QFileDialog.getSaveFileName(w,'Save transcript','Transcript.txt','Text (*.txt)')
    if path:
        try:Path(path).write_text(text,encoding='utf-8')
        except Exception as e:warning(w,e)
class FileJob(QThread):
    progress=Signal(float,float)
    def __init__(self,path):
        super().__init__()
        self.path=path
        self.cancel=threading.Event()
        self.keep=opt.flag('history-on')
        self.text=''
        self.problem=''
    def run(self):
        try:
            import engine,filespeech
            if self.cancel.is_set():return
            rec=engine.load(model)
            self.text=filespeech.transcribe(self.path,rec,opt.rules(),self.cancel.is_set,self.progress.emit)
        except Exception as e:self.problem=str(e) or type(e).__name__
class Pages:
    def build_pages(self):
        self.job=None
        self.dirty=False
        self.controls()
        self.dictionary()
        self.import_tab()
        self.history_tab()
        self.tabs.currentChanged.connect(self.change_page)
    def change_page(self,i):
        if i!=0 and self.stream is not None:self.stop('Test stopped.')
        if i==4:self.history_load()
        if i==1:self.refresh_shortcut()
    def controls(self):
        v=tab(self.tabs,'Controls')
        a=self.make_card(v)
        note(a,'Recording shortcut','heading')
        h=row(a)
        self.mod=QComboBox()
        self.mod.addItems(list(opt.mods))
        self.mod.setAccessibleName('Shortcut modifiers')
        self.key=QComboBox()
        self.key.addItems(list(opt.keys))
        self.key.setAccessibleName('Shortcut key')
        h.addWidget(self.mod,3)
        h.addWidget(self.key,2)
        button(h,'Apply shortcut',self.apply_key,True)
        self.keynote=note(a,'')
        b=self.make_card(v)
        note(b,'Recording mode','heading')
        self.mode=QComboBox()
        self.mode.setAccessibleName('Recording mode')
        self.mode.addItems(['Hold to record','Press to start and stop'])
        self.mode.setCurrentIndex(int(opt.flag('toggle-mode')))
        self.mode.currentIndexChanged.connect(self.mode_changed)
        b.addWidget(self.mode)
        self.modehint=note(b,'')
        self.wave=self.option(b,'Floating waveform','Show the audio level, elapsed time and processing status.',not opt.flag('hide-wave'),lambda on:self.flip('hide-wave',not on,self.wave,True))
        note(v,'Press Esc to discard a recording. Both modes stop at two minutes.')
        v.addStretch()
    def flip(self,name,on,switch,invert=False):
        try:opt.setting(name,on)
        except Exception as e:
            switch.setChecked(opt.flag(name)!=invert)
            warning(self,e)
    def mode_changed(self,i):
        try:opt.setting('toggle-mode',bool(i))
        except Exception as e:
            self.mode.blockSignals(True)
            self.mode.setCurrentIndex(int(opt.flag('toggle-mode')))
            self.mode.blockSignals(False)
            warning(self,e)
        self.footer()
    def footer(self):
        mode=opt.flag('toggle-mode')
        self.action.setText('Press' if mode else 'Hold')
        self.keycap.setText(opt.shortcut(opt.hotkey()))
        self.actionHint.setText('to start or stop' if mode else 'to record')
        self.modehint.setText('Press the shortcut once to start and again to transcribe.' if mode else 'Release the shortcut to transcribe.')
    def refresh_shortcut(self):
        self.known_key=opt.hotkey()
        a,b=self.known_key
        self.mod.setCurrentText(a)
        self.key.setCurrentText(b)
        self.keynote.setText('Choose a combination that other apps do not use. Handy uses Ctrl + Space.')
        self.footer()
    def apply_key(self):
        pair=self.mod.currentText(),self.key.currentText()
        if pair in [('Ctrl','Space'),('Alt','Space'),('Alt','F4'),('Ctrl','V')]:
            self.keynote.setText('Choose another shortcut to avoid a conflict with paste, Handy or Windows.')
            return
        try:
            opt.setkey(pair)
            self.known_key=pair
            self.footer()
            self.keynote.setText('Saved. Dandy will notify you if Windows rejects the shortcut.')
        except Exception as e:warning(self,e)
    def dictionary(self):
        v=tab(self.tabs,'Dictionary')
        note(v,'Phrase replacements','heading')
        note(v,'Matches ignore case and use whole words. Rules run from top to bottom on desktop and file transcripts.')
        self.table=QTableWidget(0,2)
        self.table.setHorizontalHeaderLabels(['When Dandy hears','Replace with'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setShowGrid(False)
        self.table.verticalHeader().hide()
        self.table.setAlternatingRowColors(True)
        self.table.setMinimumHeight(160)
        v.addWidget(self.table,1)
        try:
            for a,b in opt.pairs(opt.rules()):self.add_pair(a,b)
        except Exception as e:warning(self,e)
        self.table.clearSelection()
        self.table.itemChanged.connect(self.edited)
        h=row(v)
        button(h,'Add rule',self.new_rule)
        button(h,'Remove',self.erase_rule)
        h.addStretch()
        button(h,'Load TXT',self.load_terms)
        button(h,'Save rules',self.save_terms,True)
        self.example=QLineEdit()
        self.example.setPlaceholderText('Try a phrase here, such as “git hub”')
        self.example.setMaxLength(220)
        self.example.textChanged.connect(self.preview)
        v.addWidget(self.example)
        self.previewLabel=note(v,'Double-click a cell to edit. Save rules to apply your changes.')
        self.dirty=False
    def edited(self,*args):
        self.dirty=True
        self.tabs.setTabText(2,'Dictionary *')
        self.preview()
    def add_pair(self,a,b):
        n=self.table.rowCount()
        self.table.insertRow(n)
        self.table.setItem(n,0,QTableWidgetItem(a))
        self.table.setItem(n,1,QTableWidgetItem(b))
    def new_rule(self):
        self.add_pair('','')
        self.table.setCurrentCell(self.table.rowCount()-1,0)
        self.table.editItem(self.table.currentItem())
    def erase_rule(self):
        if self.table.currentRow()>=0:
            self.table.removeRow(self.table.currentRow())
            self.edited()
    def values(self):
        return [(self.table.item(i,0).text(),self.table.item(i,1).text()) for i in range(self.table.rowCount())]
    def preview(self,*args):
        if not hasattr(self,'example'):return
        try:
            from replacements import fix
            text=self.example.text()
            out=fix(text,'\n'.join(a+' => '+b for a,b in self.values())) if text else 'Save rules to apply your changes.'
            self.previewLabel.setText(out[:160])
        except AttributeError:pass
    def load_terms(self):
        path,_=QFileDialog.getOpenFileName(self,'Load a replacement list','','Text files (*.txt)')
        if not path:return
        try:
            pairs=opt.pairs(Path(path).read_text(encoding='utf-8-sig'))
            if not pairs:raise ValueError('Use the format original => replacement, one rule per line.')
            if QMessageBox.question(self,'Load rules','Replace the rows in this editor? Your saved rules stay unchanged until you save.')!=QMessageBox.Yes:return
            self.table.setRowCount(0)
            for a,b in pairs:self.add_pair(a,b)
            self.edited()
        except Exception as e:warning(self,e)
    def save_terms(self):
        try:
            opt.save_pairs(self.values())
            self.dirty=False
            self.tabs.setTabText(2,'Dictionary')
            self.previewLabel.setText('Rules saved for future transcripts.')
            return True
        except Exception as e:warning(self,e)
        return False
    def import_tab(self):
        v=tab(self.tabs,'Files')
        h=row(v)
        note(h,'Transcribe a file','heading')
        h.addStretch()
        self.choosebtn=button(h,'Choose file',self.choose_file,True)
        self.cancelbtn=button(h,'Cancel',self.cancel_file)
        self.cancelbtn.hide()
        note(v,'WAV, MP3, M4A, AAC, FLAC, OGG, Opus, WMA, MP4 or WebM. Dandy uses the first audio track.')
        self.progressbar=QProgressBar()
        self.progressbar.setTextVisible(False)
        self.progressbar.setFixedHeight(7)
        self.progressbar.hide()
        v.addWidget(self.progressbar)
        self.filelabel=note(v,'Processed locally. File transcripts are never pasted automatically.')
        self.result=QPlainTextEdit()
        self.result.setPlaceholderText('Choose an audio file. You can edit the transcript here before saving.')
        v.addWidget(self.result,1)
        h=row(v)
        self.clearbtn=button(h,'Clear',self.result.clear)
        h.addStretch()
        self.copybtn=button(h,'Copy text',lambda:self.copy_text(self.result.toPlainText(),self.filelabel))
        self.exportbtn=button(h,'Save TXT',lambda:export(self,self.result.toPlainText()))
        self.result.textChanged.connect(self.result_buttons)
        self.result_buttons()
    def result_buttons(self):
        for x in (self.copybtn,self.exportbtn,self.clearbtn):x.setEnabled(self.job is None and bool(self.result.toPlainText()))
    def choose_file(self):
        path,_=QFileDialog.getOpenFileName(self,'Transcribe locally','','Audio and video (*.mp3 *.wav *.ogg *.opus *.m4a *.flac *.aac *.mp4 *.webm *.wma)')
        if not path:return
        if self.result.toPlainText() and QMessageBox.question(self,'Replace transcript','Replace the text currently shown in Files?')!=QMessageBox.Yes:return
        self.begin_file(path)
    def begin_file(self,path):
        self.job=FileJob(path)
        self.result.clear()
        self.result.setReadOnly(True)
        self.choosebtn.hide()
        self.cancelbtn.show()
        self.cancelbtn.setEnabled(True)
        self.progressbar.setRange(0,0)
        self.progressbar.show()
        self.filelabel.setText('Opening '+Path(path).name[:65]+'…')
        self.job.progress.connect(self.file_progress)
        self.job.finished.connect(self.file_done)
        self.job.start()
    def file_progress(self,n,total):
        if total>0:
            self.progressbar.setRange(0,100)
            self.progressbar.setValue(min(100,int(100*n/total)))
        self.filelabel.setText('Processed %d min %02d sec of audio'%divmod(int(n),60))
    def cancel_file(self):
        self.job.cancel.set()
        self.cancelbtn.setEnabled(False)
        self.filelabel.setText('Stopping after the current segment…')
    def file_done(self):
        job,self.job=self.job,None
        self.progressbar.hide()
        self.cancelbtn.hide()
        self.choosebtn.show()
        self.result.setReadOnly(False)
        if job.cancel.is_set():self.filelabel.setText('Cancelled. No file transcript saved.')
        elif job.problem:self.filelabel.setText('Could not transcribe this file. '+job.problem[:160])
        elif not job.text:self.filelabel.setText('No speech recognized in this audio track.')
        else:
            self.result.setPlainText(job.text)
            self.filelabel.setText('Complete   ·   '+str(len(job.text.split()))+' words   ·   '+Path(job.path).name[:48])
            if job.keep:
                try:opt.remember('File',job.text)
                except Exception as e:warning(self,e)
        job.deleteLater()
        self.result_buttons()
        if self.tabs.currentIndex()==4:self.history_load()
    def copy_text(self,text,feedback):
        if text:
            QApplication.clipboard().setText(text)
            feedback.setText('Copied to clipboard.')
    def history_tab(self):
        v=tab(self.tabs,'History')
        s=opt.flag('history-on')
        self.history_switch=self.option(v,'Keep transcript history','Save the last 25 transcripts in plain text on this PC. Audio is never saved.',s,self.change_history)
        self.hint=note(v,'Turning history off stops new entries. Clear all removes existing ones.')
        h=row(v)
        self.entries=QComboBox()
        self.entries.setAccessibleName('Saved transcripts')
        self.entries.setMinimumContentsLength(14)
        self.entries.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.entries.currentIndexChanged.connect(self.display_entry)
        h.addWidget(self.entries,1)
        button(h,'Refresh',self.history_load)
        self.body=QPlainTextEdit()
        self.body.setReadOnly(True)
        self.body.setPlaceholderText('No transcripts saved.')
        v.addWidget(self.body,1)
        h=row(v)
        self.delbtn=button(h,'Delete',self.delete_one)
        self.allbtn=button(h,'Clear all',self.clear_all)
        h.addStretch()
        self.histcopy=button(h,'Copy text',lambda:self.copy_text(self.body.toPlainText(),self.hint))
        self.histexport=button(h,'Save TXT',lambda:export(self,self.body.toPlainText()))
    def change_history(self,on):
        self.flip('history-on',on,self.history_switch)
        self.hint.setText('New transcripts will be saved locally.' if opt.flag('history-on') else 'Saving is off. Clear all removes existing entries.')
    def history_load(self):
        self.entries.blockSignals(True)
        self.entries.clear()
        self.rows=[]
        try:
            self.rows=opt.entries()
            for i,t,source,text in self.rows:
                self.entries.addItem(time.strftime('%b %d   %I:%M:%S %p',time.localtime(t))+'   ·   '+source+'   ·   '+str(len(text.split()))+' words')
        except Exception as e:warning(self,e)
        self.entries.blockSignals(False)
        self.display_entry(self.entries.currentIndex())
        for b in (self.delbtn,self.allbtn,self.histcopy,self.histexport):b.setEnabled(bool(self.rows))
    def display_entry(self,i):
        self.body.setPlainText(self.rows[i][3] if i>=0 else '')
    def delete_one(self):
        if self.rows and QMessageBox.question(self,'Delete transcript','Remove this entry from history?')==QMessageBox.Yes:
            opt.remove(self.rows[self.entries.currentIndex()][0])
            self.history_load()
    def clear_all(self):
        if QMessageBox.question(self,'Clear history','Delete all saved transcript entries on this PC?')==QMessageBox.Yes:
            opt.remove()
            self.history_load()
    def allow_close(self):
        if self.job is not None:
            self.tabs.setCurrentIndex(3)
            self.filelabel.setText('Cancel the import or wait for it to finish before closing.')
            return False
        if self.dirty:
            answer=QMessageBox.question(self,'Dictionary','Save your changes to the dictionary?',QMessageBox.Save|QMessageBox.Discard|QMessageBox.Cancel)
            if answer==QMessageBox.Cancel or (answer==QMessageBox.Save and not self.save_terms()):return False
        if self.result.toPlainText() and QMessageBox.question(self,'Close Files','Close and discard the transcript shown in Files? Exported TXT files and saved history are unaffected.')!=QMessageBox.Yes:return False
        return True
