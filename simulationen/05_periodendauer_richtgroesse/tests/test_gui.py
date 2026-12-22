# GUI-Prüfprogramm (Linux/X11, Tkinter, NumPy, Matplotlib, Pillow).
# Aus dem Ordner tests ausführen; erzeugt lokale Testausgaben.
import sys,os,time,pathlib,importlib.util,json,math,traceback
from PIL import ImageGrab
import tkinter as tk
rootdir=pathlib.Path(__file__).parent.resolve();spec=importlib.util.spec_from_file_location('sim05',rootdir/'../periodendauer_richtgroesse.py');m=importlib.util.module_from_spec(spec);sys.modules['sim05']=m;spec.loader.exec_module(m);out=[]
def check(name,ok,details=''):
 out.append({'name':name,'passed':bool(ok),'details':str(details)});print('OK' if ok else 'FAIL',name,details,flush=True)
def flush(r):r.update_idletasks();r.update();r.update_idletasks()
def shot(r,name):
 flush(r);time.sleep(.12);r.update_idletasks();im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();im.crop((x,y,x+w,y+h)).save(rootdir/name);print('SCREEN',name,w,h,flush=True)
def changed_entry(app,key,text):
 e=app.entries[key];e.focus_force();e.delete(0,'end');e.insert(0,text);e.event_generate('<Return>');flush(app.root)
def count(app,text):app.n_entry.delete(0,'end');app.n_entry.insert(0,text);app.n_entry.event_generate('<Return>');app.refresh_watch();flush(app.root)
root=tk.Tk();errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v));a=m.App(root);flush(root);root.after_cancel(a.after_id);a.after_id=None;root.geometry('1326x722+10+10');flush(root);print('WINDOW',root.winfo_width(),root.winfo_height(),flush=True)
check('Tkinter-Start, Standardmodus und keine Theorieanzeige',a.mode.get()=='Experimentiermodus' and not a.theory_label.winfo_ismapped() and not a.theory_cb.winfo_ismapped());check('Standardparameter der Referenz 01',a.p==m.DEFAULT);check('MathText-Tabellenkopf und gemeinsame Sans-Schrift',len(a.heading_images)==7 and m._mpl.rcParams['font.sans-serif'][0]==m.UI_FONT and a.theory_label._math_image is not None);check('Initiale progressive Kurve',max(a.trace.get_xdata())==0.0)
# Actual display controls and time sequence using real GUI callbacks.
changed_entry(a,'m','0,3');check('Direkteingabe Masse 0,3 synchron',abs(a.p.m-.3)<1e-10 and abs(a.scales['m'].get()-.3)<1e-10 and a.paramvars['m'].get()=='0,3',a.p)
a.scales['D'].set(20.);a.slider_changed('D',20.);flush(root);check('Richtgrößenregler synchron',a.p.D==20 and a.paramvars['D'].get()=='20',a.p)
changed_entry(a,'A','5,5');check('Amplitude 5,5 cm direkte Eingabe',a.p.A==5.5,a.p)
changed_entry(a,'D','30');changed_entry(a,'m','0,1');check('Amplitude bei Änderung m/D automatisch begrenzt',a.p.A<=m.amplitude_limit(a.p.m,a.p.D),a.p)
prev=a.p;changed_entry(a,'m','NaN');check('Ungültiger Parameter wird verworfen',a.p==prev,a.status.get());a.reset_btn.invoke();flush(root);check('Startwerte wiederhergestellt',a.p==m.DEFAULT and a.clock.t==0 and a.nvar.get()=='5')
# Actual user buttons (clock advance controlled, only measured time—not a theoretical period).
a.watch_start_btn.invoke();a.clock.advance(a.clock.last+.5);a.refresh_watch();check('Stoppuhr zählt bei ruhender Animation nicht',a.clock.watch==0 and a.watch_state.get()=='wartet auf Bewegung');a.play_btn.invoke();a.clock.advance(a.clock.last+2.123);a.watch_stop_btn.invoke();a.play_btn.invoke();flush(root);check('Stoppuhr-Start/Stop unabhängig von Bewegung',2.10<a.clock.watch<2.8 and not a.clock.running and not a.clock.watch_running,a.watch_read.get());count(a,'3');check('T mess aus tatsächlicher Zeit / N',a.record_btn.instate(['!disabled']) and 'T_{' in a.meas_read.get(),a.meas_read.get());a.record_btn.invoke();flush(root);r=a.measurements.rows[0];check('Messung übernommen, nicht theoretisch ersetzt',abs(r.T-r.dt/3)<1e-12 and abs(r.T-r.T_theory)>.05,r)

# Real event-loop and real monotonic timing at different playback speeds.
import time, _tkinter
for tempo in (.25,1.,2.):
 a.reset_params();a.clock.last=time.monotonic();a.speedvar.set(str(tempo));a.commit_speed();a.watch_start_btn.invoke();start_before=time.monotonic();a.play_btn.invoke();start_after=time.monotonic();start_clock=a.clock.last
 a.after_id=root.after(15,a.tick);start=time.monotonic()
 while time.monotonic()-start<.40:
  root.tk.dooneevent(_tkinter.ALL_EVENTS | _tkinter.DONT_WAIT);time.sleep(.008)
 stop_before=time.monotonic();a.watch_stop_btn.invoke();stop_after=time.monotonic();stop_clock=a.clock.last;a.play_btn.invoke();root.after_cancel(a.after_id)
 exact=tempo*(stop_clock-start_clock);lower=tempo*max(0.,stop_before-start_after);upper=tempo*(stop_after-start_before)
 check(f'Echte Tk-Wiedergabe bei Tempo {tempo}: Stoppuhr in Simulationszeit',abs(a.clock.watch-exact)<1e-8 and lower-.01<=a.clock.watch<=upper+.01 and a.clock.watch>0,(a.clock.watch,exact,lower,upper))
a.reset_params()

# Time markers actually selected through chart mouse callbacks and the direct marker fields.
a.clock.t=5.1;a.draw_experiment();flush(root);ax=a.time_ax;w=a.time_canvas.get_tk_widget();x0,y0=ax.transData.transform((1.1,0));x1,y1=ax.transData.transform((3.45,0));
# Tk pixel y is top down; matplotlib y is bottom up.
w.event_generate('<ButtonPress-1>',x=int(x0),y=int(w.winfo_height()-y0));w.event_generate('<B1-Motion>',x=int(x1),y=int(w.winfo_height()-y1));w.event_generate('<ButtonRelease-1>',x=int(x1),y=int(w.winfo_height()-y1));flush(root);check('Zeitmarke im echten Diagramm per Maus verschoben',max(a.mark)>3.3 and max(a.mark)<3.6,a.mark)
a.markvars[0].set('1,2');a.commit_marker(0);a.markvars[1].set('3,4');a.commit_marker(1);flush(root);check('Zwei freie Zeitmarken mit Δt=2,2 s',abs(a.mark[0]-1.2)<1e-10 and abs(a.mark[1]-3.4)<1e-10 and '2,200' in a.delta_read.get(),a.delta_read.get());count(a,'2');a.marks_btn.invoke();flush(root);check('Zeitmarkenmessung gespeichert',len(a.measurements.rows)==2 and a.measurements.rows[1].dt==2.2,a.measurements.rows[1]);
check('Fortschreitender Kurvenaufbau nur bis simulierter Zeit',max(a.trace.get_xdata())<=a.clock.t+1e-10 and abs(max(a.trace.get_xdata())-a.clock.t)<1e-9)
# Change params resets unrecorded attempt but not saved data.
old=tuple(a.measurements.rows);changed_entry(a,'m','0,4');check('Parameteränderung verändert keine gespeicherten Zeilen, Zeit reset',tuple(a.measurements.rows)==old and a.clock.t==0 and a.clock.watch==0,a.p)
# Edit via dialog with actual widget callback and row delete.
a.tabs.select(a.analysis);flush(root);a.tree.selection_set('1');flush(root);a.edit_btn.invoke();flush(root);d=a.edit_dialog;a.edit_fields['N'].set('4');a.edit_fields['dt'].set('3,7');a.edit_save();flush(root);check('Bearbeitung N und Δt aktualisiert T',a.measurements.get(1).N==4 and a.measurements.get(1).dt==3.7 and abs(a.measurements.get(1).T-.925)<1e-10,a.measurements.get(1));a.tree.selection_set('2');flush(root);a.delete_btn.invoke();flush(root);check('Einzelnes Löschen',len(a.measurements.rows)==1 and a.tree.get_children()==('1',))
a.measurements.clear();
# Deliberately non-exact mock data for UI inspection; no example data preloaded in the app.
for mm,dt in [(0.10,2.88),(.20,4.12),(.30,5.02),(.40,5.79),(.50,6.52),(.60,7.00)]:a.measurements.add(m.Params(mm,12,3),5,dt)
a.refresh_table();a.xkey.set(m.AXIS_KEYS[0]);a.ykey.set(m.AXIS_KEYS[4]);a.fitname.set('Keine');a.draw_analysis();flush(root);check('Experimentiermodus: Messpunkte ohne automatische Ausgleichsfunktion',a.active_fit is None and len(a.analysis_ax.collections)==1 and not a.theory_cb.winfo_ismapped());
for name in m.FIT_NAMES[1:]:a.fitname.set(name);a.draw_analysis();flush(root);check('Ausgleich auswählbar: '+name,a.active_fit is not None and len(a.analysis_ax.lines)>=1 and len(a.fit_read.get())>0,a.fit_read.get())
# Every available axis selection for both x and y; values sane.
for x in m.AXIS_KEYS:
 for y in m.AXIS_KEYS:
  a.xkey.set(x);a.ykey.set(y);a.fitname.set('Keine');a.draw_analysis();
  assert a.analysis_ax.get_xlabel()==m.AXES[x][0] and a.analysis_ax.get_ylabel()==m.AXES[y][0]
check('Alle 64 Achsenkombinationen aufgebaut',True);a.xkey.set(m.AXIS_KEYS[0]);a.ykey.set(m.AXIS_KEYS[4]);a.fitname.set(m.FIT_NAMES[2]);a.draw_analysis();flush(root);shot(root,'Simulation05_Auswertung_1366x768.png');
# Exports via button (mock only native file chooser to obtain paths). Actual file save via button callback.
a.dialog.asksaveasfilename=lambda **kw:str(rootdir/'test_messwerte.csv' if 'CSV' in kw.get('filetypes',[('', '')])[0][0] else rootdir/'test_diagramm.png');a.csv_btn.invoke();flush(root);check('CSV-Export über GUI', (rootdir/'test_messwerte.csv').exists() and ';0,1;12;3;5;2,88;0,576' in (rootdir/'test_messwerte.csv').read_text(encoding='utf-8-sig'));a.image_btn.invoke();flush(root);check('Diagrammexport PNG über GUI',(rootdir/'test_diagramm.png').exists() and (rootdir/'test_diagramm.png').stat().st_size>10000)
a.mode.set('Demonstrationsmodus');a.mode_changed();flush(root);a.theory_compare.set(True);a.draw_analysis();flush(root);check('Demonstrationsmodus: theoretische Vergleichspunkte nur optional',len(a.analysis_ax.collections)==2 and a.theory_cb.winfo_ismapped());a.tabs.select(a.exp);flush(root);check('Demonstrationsmodus: T, f, ω und Formel sichtbar',a.theory_label.winfo_ismapped() and 'T = 2' in a.theory_text.get(),a.theory_text.get());a.mode.set('Experimentiermodus');a.mode_changed();flush(root);check('Rückkehr Experimentiermodus blendet Theorie aus',not a.theory_label.winfo_ismapped() and not a.theory_compare.get())
# Representative experiment screen: independent manual timing, illustrative data but no theoretical values.
a.reset_params();a.clock.t=3.41;a.clock.watch=2.86;a.mark=[.82,2.78];a.sync_marker();a.refresh_watch();a.draw_experiment();flush(root);shot(root,'Simulation05_Experiment_1366x768.png')
a.mode.set('Demonstrationsmodus');a.mode_changed();flush(root);shot(root,'Simulation05_Demo_1366x768.png');a.mode.set('Experimentiermodus');a.mode_changed();flush(root)
# Check smaller landscape layout. Main controls must fit within visible experiment and analysis views.
for w,h in [(1000,690),(1326,722),(1880,960)]:
 root.geometry(f'{w}x{h}+8+8');flush(root);a.tabs.select(a.exp);flush(root);rootw,rooth=root.winfo_width(),root.winfo_height();controls=[a.play_btn,a.reset_btn,a.watch_start_btn,a.record_btn,a.marks_btn,a.n_entry,a.speed_entry];bad=[]
 for wgt in controls:
  x=wgt.winfo_rootx()-root.winfo_rootx();y=wgt.winfo_rooty()-root.winfo_rooty();
  if x<0 or y<0 or x+wgt.winfo_width()>rootw or y+wgt.winfo_height()>rooth:bad.append(str(wgt))
 check(f'Experiment Hauptbedienelemente bei {w}×{h} sichtbar',not bad,bad);a.tabs.select(a.analysis);flush(root);bad=[]
 for wgt in [a.csv_btn,a.clear_btn,a.edit_btn,a.image_btn,a.fit_box,a.x_box,a.y_box]:
  x=wgt.winfo_rootx()-root.winfo_rootx();y=wgt.winfo_rooty()-root.winfo_rooty();
  if x<0 or y<0 or x+wgt.winfo_width()>rootw or y+wgt.winfo_height()>rooth:bad.append(str(wgt))
 check(f'Auswertung Hauptbedienelemente bei {w}×{h} sichtbar',not bad,bad)
 if w==1000:shot(root,'Simulation05_Auswertung_1000x690.png')
 if w==1880:
  shot(root,'Simulation05_Auswertung_1880x960.png');a.tabs.select(a.exp);flush(root);shot(root,'Simulation05_Experiment_1880x960.png')
# Full table reset through actual GUI callback, with test confirmation.
a.message.askyesno=lambda *args,**kwargs:True;a.clear_btn.invoke();flush(root);check('Tabellenreset löscht alle Messwerte und setzt Nummerierung zurück',not a.measurements.rows and a.measurements.next_number==1 and not a.tree.get_children());check('Keine unbehandelten Tk-Callbackfehler',not errors,errors);a.close();(rootdir/'gui-results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print('FINAL',sum(x['passed'] for x in out),'/',len(out),flush=True)
