import acsys.dpm
from scipy.signal import find_peaks
from scipy.optimize import curve_fit
import numpy as np
import os

def gauss(x, *p):
    A, mu, sigma, offset = p
    return A*np.exp(-(x-mu)**2/(2.*sigma**2))+offset

def peak_finder(x,height,prominence,distance):
    peaksx, _ = find_peaks(x, height=height,prominence=prominence,distance=distance)
    pxx = []
    for xx in peaksx:
        pxx.append(x[int(xx)])

    pxx = np.asarray(pxx)
    pxt = np.asarray(pxt)

    dtx =[]
    for i in range (1,len(pxx)):
        dtx.append(pxt[i] - pxt[i-1])
    dtx = np.asarray(dtx)

    return (pxt, pxx, dtx)

def fit_mwr(xdata,ydata):
    popt, pcov = curve_fit(gauss, xdata, ydata, p0=[10,0,5,0], bounds=([0,-12,0,-1000],[1000,12,12,1000]))
    return popt

async def my_app(con):
    async with acsys.dpm.DPMContext(con) as dpm:
        await dpm.add_entry(0,'E:TOR860@E,1D,E,40')
        await dpm.add_entry(1,'E:NBMI12WV[0:6000]@E,1D,E,40')
        await dpm.add_entry(2,'E:NBMI12WV[6001:12002]@E,1D,E,40')
        await dpm.add_entry(3,'E:M875DS[]@E,1D,E,40')
        await dpm.add_entry(4,'E:M876DS[]@E,1D,E,40')

        await dpm.start()

        NEVENT=50 # analyze every 50th event
        n=-1
        kTOR    = 1 << 0  # 1  (0b00001)
        kRWM1   = 1 << 1  # 2  (0b00010)
        kRWM2   = 1 << 2  # 4  (0b00100)
        kMWR875 = 1 << 3  # 8  (0b01000)
        kMWR876 = 1 << 4  # 16 (0b10000)
        
        dev=0b0
        xx=[]
        tstamp=""
        full_data=[]
        tor860=0
        m875=[]
        m876=[]
        async for evt_res in dpm:
            if evt_res.isReadingFor(0):
                tor860=evt_res.data
                dev= dev | kTOR
            if evt_res.isReadingFor(1):
                tstamp=evt_res.stamp
                full_data[0:0]=evt_res.data
                dev= dev | kRWM1
            if evt_res.isReadingFor(2):
                full_data.extend(evt_res.data)
                dev= dev | kRWM2
            if evt_res.isReadingFor(3):
                m875=-np.array(evt_res.data[104:200])
                dev= dev | kMWR875
            if evt_res.isReadingFor(4):
                m876=-np.array(evt_res.data[104:200])
                dev= dev | kMWR876
                
            if dev == 31: #all 5 bits set
                dev=0b0
                n+=1
                if n%NEVENT!=0:
                    full_data=[]
                    continue
                if tor860<1:
                    print("No beam")
                    continue
                xx=np.linspace(0,12000,12000)
                xx*=0.16 #to get it in ns 6GS
                yy=np.array(full_data[0:12000])
                peaks, _ = find_peaks(yy,prominence=(15,200),distance=50)
                print("Event #",n)
                print("Number of bunches ",len(peaks))
                print("Average distance between peaks ",np.average(np.diff(peaks))*0.16," ns")
                
                nf=0
                gfit=[]
                for p in peaks:
                    p0=[(yy[p]-yy[p-40])/4,xx[p],4,yy[p-40]]
                    bnds=([0,xx[p-40],0.1,yy[p-40]],[1000,xx[p+40],20,yy[p]])
                    try:
                        coeff, var_matrix = curve_fit(gauss,xx[p-40:p+40],yy[p-40:p+40], sigma=0.1*yy[p-40:p+40]+0.2, p0=p0, bounds=bnds ,maxfev=5000)
                        xax=xx[p-40:p+40]
                        gfit.append(coeff[2])
                    except Exception as e:
                        print(e)

                xdata=np.linspace(-11.75,11.75,48)
                M875H=fit_mwr(xdata,m875[0:48])
                M875V=fit_mwr(xdata,m875[48:96])
                M876H=fit_mwr(xdata,m876[0:48])
                M876V=fit_mwr(xdata,m876[48:96])
                            
                gfit=np.array(gfit)
                print(tstamp.isoformat(),n, len(gfit), np.mean(gfit), np.std(gfit))
                outdir=os.getenv('WEBDATA', './data')
                with open(f"{outdir}/summary.csv", "a") as file:
                    file.write(tstamp.isoformat()+","+",".join(map(str,[len(peaks),np.average(np.diff(xx[peaks])), len(gfit), np.mean(gfit), np.std(gfit), M875H[1],M875H[2],M875V[1],M875V[2],M876H[1],M876H[2],M876V[1],M876V[2]]))+"\n")
                with open(f"{outdir}/last_event.csv","w") as file:
                    file.write("M875H,"+tstamp.isoformat()+","+",".join(map(str,m875[0:48]))+","+",".join(map(str,M875H))+"\n")
                    file.write("M875V,"+tstamp.isoformat()+","+",".join(map(str,m875[48:96]))+","+",".join(map(str,M875V))+"\n")
                    file.write("M876H,"+tstamp.isoformat()+","+",".join(map(str,m876[0:48]))+","+",".join(map(str,M876H))+"\n")
                    file.write("M876V,"+tstamp.isoformat()+","+",".join(map(str,m876[48:96]))+","+",".join(map(str,M876V))+"\n")
                    file.write("RWM,"+tstamp.isoformat()+","+",".join(map(str,full_data[:-3]))+","+",".join(map(str,[len(peaks),np.mean(gfit),np.std(gfit),np.average(np.diff(xx[peaks]))]))+"\n")

                full_data=[]
            
acsys.run_client(my_app)
