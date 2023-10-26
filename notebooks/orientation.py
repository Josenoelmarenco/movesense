"""Tämä kirjasto sisältää Juha Kopun Movesense_analyysi.ipyng työkirjasta muodostetut funktiot,
joita voidaan käyttää osana omien projektiin liittyvien MoveSense-anturien mittaustietojen
käsittelyyn ja visualisointiin liittyvien työkirjojen ja koodien kehittämisessä."""

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from scipy import signal

def get_components(data):
    """Jakaa datan komponentteihin. Data jaetaan erillisiksi taulukoiksi (numpy.array). Samalla muunnetaan 
    kulmanopeuksien yksiköt asteista sekunnissa (deg/s) radiaaneihin sekunnissa (rad/s).

    Parametrit
    ----------
    data: pandas.DataFrame
        koko mittausdata sisältäen aikaleimat, kiihtyvyys-, kulmanopeus- ja magnetometrianturien antamat tulokset.
    
    Tulokset
    --------
    time: 1-d numpy.ndarray
        aikaleimat muunnettuna sekunneiksi (s)
    gx, gy, gz: 1-D numpy.ndarray
        kiihtyvyydet x-, y- ja z-suuntaan (sisältävät painovoiman) yksiköissä (m/s^2)
    wx, wy, wz: 1-D numpy.ndarray
        kulmanopeudet x-, y- ma z-suuntaan yksiköissä (rad/s)

    Esimerkkejä
    -----------
    import matplotlib.pyplot as plt
    import pandas as pd
    import orientation as olib

    filename = "mittaustiedosto.csv"
    data = pd.read_csv(filename)
    time, gx, gy, gz, wx, wy, wz = olib.get_components(data)
    
    plt.plot(time, gx, label = 'x')
    plt.plot(time, gy, label = 'y')
    plt.plot(time, gz, label = 'z')
    plt.title(filename)
    plt.ylabel('Kiihtyvyys (m/s^2)')
    plt.xlabel('Aika (s)')
    plt.legend()
    plt.show()
    """

    data_numpy = data.to_numpy()
    time = (data_numpy[:,0] - data_numpy[0,0])*1e-3 # aika sekunteina
    gx = data_numpy[:,1]  # kiihtyvyydet (sisältää painovoiman)
    gy = data_numpy[:,2]
    gz = data_numpy[:,3]
    wx = data_numpy[:,4]*np.pi/180   # kulmanopeudet (rad/s)
    wy = data_numpy[:,5]*np.pi/180
    wz = data_numpy[:,6]*np.pi/180
    # Magnetometrituloksia ei käytetä

    return time, gx, gy, gz, wx, wy, wz

def smooth_curve(x, factor = 0.9):
    """Suorittaa yksinkertaisen kohinanpoiston raakadatalle. Kunkin aikasarjan jokainen piste korvataan 
    kyseisen pisteen ja sitä edeltävän pisteen painotettuna keskiarvona.

    Parametrit
    ----------
    x: 1-d numpy.ndarray
        raakadata, esim. x-suuntainen kiihtyvyys
    factor: scalar
        painokerroin 0.0 ja 1.0 väliltä. Oletusarvo on 0.9.

    Tulokset
    --------
    y: 1-d numpy.ndarray
        Suodatettu data

    Esimerkkejä
    -----------
    import matplotlib.pyplot as plt
    import pandas as pd
    import orientation as olib

    filename = "mittaustiedosto.csv"
    data = pd.read_csv(filename)
    time, fx, fy, fz, wx, wy, wz = olib.get_components(data)
    fx_filt = olib.smoothed_curve(fx)

    plt.plot(time, fx, label = 'raakadata')
    plt.plot(time, fx_filt, label = 'suodatettu')
    plt.title('X-suuntainen kiihtyvyys')
    plt.xlabel('Aika (s)')
    plt.ylabel('Kiihtyvyys (m/s^2)')
    plt.legend()
    plt.show()

    Lähde
    -----
    F. Chollet: Deep Learning with Python, 1st ed. (Manning Publications)"""

    y = np.zeros_like(x, dtype = float)
    y[0] = x[0]
    for i in range(1, len(x)):
        y[i] = factor*y[i-1] + (1 - factor)*x[i]
    return y


def matrix_gravity(gx, gy, gz, gi = [1, 0, 0]):
    """Alustaa kiertomatriisin painovoimavektorin suunnan mukaisesti.

    Parametrit
    ----------
    gx, gy, gz: 1-D numpy.ndarray
        x-, y- ja z-suuntaiset kiihtyvyysanturin alkuarvot levossa (m/s^2)

    gi: list
        anturin orientaatio x-, y- ja z-suunnassa, oletus = [1, 0, 0]

    Tulokset
    --------
    rm: 2-D numpy.ndarray
        3x3 aloituskiertomatriisi, joka kertoo anturin alkukiertymän suhteessa painovoimaan

    Esimerkkejä
    -----------
    # Esimerkki 1
    N = len(time) # Määritä aika-vektorin pituus
    rm0 = matrix_gravity(gx[0], gy[0], gz[0]) # Laske kiertomatriisin alkuarvo

    # Esimerkki 2
    N = len(time)
    # Anturi on käännetty ylösalaisin
    rm0 = matrix_gravity(fx[0], fy[0], fz[0], gi = [-1, 0, 0])
    """
    
    # Laske keskiarvo kiihtyvyysvektorin normista
    gf = np.array([np.mean(gx), np.mean(gy), np.mean(gz)])
    g0 = np.linalg.norm(gf)
    gi = g0*np.array(gi)
    nvector = np.cross(gf, gi) 
    [nx, ny, nz] = nvector / np.linalg.norm(nvector)
    angle = np.arccos(np.dot(gi,gf)/g0**2)
    rxx = np.cos(angle)+nx**2*(1-np.cos(angle))
    rxy = nx*ny*(1-np.cos(angle))-nz*np.sin(angle)
    rxz = nx*nz*(1-np.cos(angle))+ny*np.sin(angle)
    ryx = nx*ny*(1-np.cos(angle))+nz*np.sin(angle)
    ryy = np.cos(angle)+ny**2*(1-np.cos(angle))
    ryz = ny*nz*(1-np.cos(angle))-nx*np.sin(angle)
    rzx = nx*nz*(1-np.cos(angle))-ny*np.sin(angle)
    rzy = ny*nz*(1-np.cos(angle))+nx*np.sin(angle)
    rzz = np.cos(angle)+nz**2*(1-np.cos(angle))
    return np.array([[rxx, rxy, rxz],[ryx, ryy, ryz],[rzx, rzy, rzz]])

def normalize(r): 
    """Korjaa kiertomatriisin päivityksen numeeriset virheet.

    Parametrit
    ----------
    r: 3x3 kiertomatriisi

    Tulokset
    --------
    rnorm: 3x3 korjattu kiertomatriis

    Esimerkkejä
    -----------
    import orientation as olib
    rnorm = olib.normalize(r)
    """
    
    xprime = np.array([r[0,0], r[1,0], r[2,0]])
    yprime = np.array([r[0,1], r[1,1], r[2,1]])
    error = np.dot(xprime, yprime)
    xort = xprime - error/2*yprime
    yort = yprime - error/2*xprime
    zort = np.cross(xort, yort)
    xnorm = xort/np.linalg.norm(xort)
    ynorm = yort/np.linalg.norm(yort)
    znorm = zort/np.linalg.norm(zort)
    return np.array([[xnorm[0], ynorm[0], znorm[0]],[xnorm[1], ynorm[1], znorm[1]],[xnorm[2], ynorm[2], znorm[2]]])

def calc_angles(time, gx, gy, gz, wx, wy, wz, gi = [1, 0, 0]):
    """Laskee kiihtyvyys- ja kulmanopeusdatojen perusteella anturin suuntakulmat.
    Kullakin aikavälillä lasketaan uusi kiertomatriisi sekä kiihtyvyys- että kulmanopeusdatan perusteella; näistä otetaan painotettu
    keskiarvo kertyvien virheiden eliminoimiseksi. Samalla lasketaan anturin z-akselin suuntakulmat sekä xz-tasoon
    projisoituna (theta) että yz-tasoon projisoituna (phi).

    Parametrit
    ----------
    time: 1-d numpy.ndarray
        Aikaleimat sekunteina
    gx, gy, gz: 1-d numpy.ndarray
        Kiihtyvyyden x-, y- ja z-komponentit (mukaanlukien painovoima) yksiköissä (m/s^2)
    wx, wy, wz: 1-d numpy.ndarray
        Kulmanopeuden x-, y- ja z-komponentit yksiköissä (rad/s)
    gi: list
        Anturin orientaatio [x, y, z], oletus = [1, 0, 0]

    Tulokset
    --------
    theta: 1-d numpy.ndarray
        Anturin z-akselin suuntakulma projisoituna xz-tasoon ilmaistuna asteina (deg)
    phi: 1-d numpy.ndarray
        Anturin z-akselin suuntakulma projisoituna yz-tasoon ilmaistuna asteina (deg)

    Esimerkkejä
    -----------
    # Esimerkki 1, anturi on oletussuuntaan, gi = [1, 0, 0]
    import matplotlib.pyplot as plt
    import pandas as pd
    import orientation as olib

    filename = "mittaustiedosto.csv"
    data = pd.read_csv(filename)
    time, gx, gy, gz, wx, wy, wz = olib.get_components(data)

    theta, phi = olib.calc_angles(time, gx, gy, gz, wx, wy, wz)
    olib.plot_angles(time, theta, phi)

    # Esimerkki 2, anturi on ylösalaisin
    theta, phi = = olib.calc_angles(time, gx, gy, gz, wx, wy, wz, [-1, 0, 0])
    """
    
    # Lähtöarvot kiertomatriisille ja poikkeamakulmille
    rm = [matrix_gravity(gx[0], gy[0], gz[0], gi = gi)] # Alusta kiertomatriisi
    theta = [np.arcsin(rm[0][0,2]/np.sqrt(rm[0][0,2]**2+rm[0][2,2]**2))*180/np.pi] # poikkeamakulma pystysuunnassa
    phi = [np.arcsin(rm[0][1,2]/np.sqrt(rm[0][1,2]**2+rm[0][2,2]**2))*180/np.pi] # poikkeamakulma vaakasuunnassa
        
    gain = 0.9 # complementary filter gain
    
    # Aikasilmukka
    for i in range(len(time)-1):
        # lasketaan uusi kiertomatriisi aikavälin lopussa kulmanopeusdatan avulla
        dt = time[i+1] - time[i]
        omega = np.array([[1, -wz[i]*dt, wy[i]*dt],[wz[i]*dt, 1, -wx[i]*dt],[-wy[i]*dt, wx[i]*dt, 1]])
        rm1 = normalize(np.matmul(rm[i], omega))    
        # toinen tapa: lasketaan kiertomatriisi kiihtyvyysanturilukemien pohjalta
        rm2 = matrix_gravity(gx[i+1], gy[i+1], gz[i+1], gi = gi)
        # yhdistetään tulokset (complementary filter)
        rm.append(normalize(gain*rm1 + (1-gain)*rm2))
        # tallennetaan päivitetyt suuntakulmat
        theta.append(np.arcsin(rm[-1][0,2]/np.sqrt(rm[-1][0,2]**2+rm[-1][2,2]**2))*180/np.pi)
        phi.append(np.arcsin(rm[-1][1,2]/np.sqrt(rm[-1][1,2]**2+rm[-1][2,2]**2))*180/np.pi)

    return np.array(theta), np.array(phi)

def plot_angles(time, theta, phi):
    """Alla lasketut poikkeamakulmat esitettynä graafisesti ajan funktiona. Pystysuuntaisiin poikkeamakulmiin on 
    lisätty etumerkinvaihto, koska kulmat ovat muuten negatiivisia (vaakatason alapuolelle)."""
    
    # huomaa merkinvaihto, koska muuten kulmat negatiivisia
    plt.plot(time, -np.array(theta), 'r', label='$\\theta$ (pystysuuntainen)') 
    plt.plot(time, phi, 'g', label='$\\phi$ (vaakasuuntainen)')
    plt.xlabel('Aika (s)')
    plt.ylabel('Kulma ($\degree$)')
    plt.legend()
    
    plt.show()