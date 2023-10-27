# mikon_kirjasto.py

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import numpy.linalg as la

def trapezoid(f, t):
    # f integroitavan funktion arvot (N, 3)
    # t aika (N,)
    # Palauttaa integraalin arvot:
    # integral (N-1, 3)
    # time (N-1,)
    
    dt = (t[1:]-t[:-1])[:, None] # Aikavälit pystyvektorina
    integral = np.cumsum((f[1:,:] + f[:-1,:])*dt/2, axis=0)
    time = t[:-1]
    
    return integral, time

def quat_mult(p, q):
    # Lasketaan kvaternioiden tulo r = p * q
    r0 = np.array([p[0]*q[0] - np.dot(p[1:], q[1:])])
    r1 = p[0]*q[1:] + q[0]*p[1:] + np.cross(p[1:], q[1:])
    r = np.concatenate((r0, r1))
    return r

def quat_norm(p):
    # Kvaternionin p normi
    return np.sqrt(np.sum(p**2))

def unit_quat(alpha, x):
    # Muodostetaan yksikkökvaternioni, joka toteuttaa kulman alpha [rad]
    # suuruisen kierron vektorin x ympäri vastapäivään
    n = x/la.norm(x + 1e-16)
    r0 = np.array([np.cos(alpha/2)])
    r1 = np.sin(alpha/2) * n
    r = np.concatenate((r0, r1))
    return r

def vec2quat(x):
    # Muunnetaan 3D vektori x kvaternioniksi r = (0, x)
    r0 = np.array([0])
    r1 = x
    r = np.concatenate((r0, r1))
    return r

def quat2vec(p):
    # Muunnetaan tyyppiä (0, x) oleva kvaternioni 
    # 3D-vektoriksi x
    return p[1:]

def quat_inv(p):
    # Kvaternionin p käänteiskvaternioni p^(-1)
    r0 = np.array([p[0]])
    r1 = -p[1:]
    r = np.concatenate((r0, r1))
    return r/quat_norm(r)**2

def quat_rotate(p, x):
    # Kierretään vektoria x tai kvaternionia (0, x)
    # kvaternionilla p kaavalla (0, x') = p * x * p^(-1)
    # Palauttaa 3D-vektorin x'
    if len(x)==3:
        y = vec2quat(x)
    else:
        y = x
    r0 = quat_mult(p, y)
    r = quat_mult(r0, quat_inv(p))
    return quat2vec(r)

def quat2matrix(q):
    # Muuntaa yksikkökvaternionit vastaaviksi kiertomatriiseiksi
    # q on tyyppiä (N, 4)
    # M on tyyppiä (N, 3, 3)
    N = q.shape[0]
    M = np.ones((N, 3, 3))
    for i in range(N):
        (s, v1, v2, v3) = q[i, :]
        M[i] = np.array([[1 - 2*(v2**2 + v3**2), 2*(v1*v2 - s*v3), 2*(v1*v3 + s*v2)],
                      [2*(v1*v2 + s*v3), 1 - 2*(v1**2 + v3**2), 2*(v2*v3 - s*v1)],
                      [2*(v1*v3 - s*v2), 2*(v2*v3 + s*v1), 1 - 2*(v1**2 + v2**2)]])
    return M

def PuraKomponentit(data):

    data_numpy = data.to_numpy()
    time = (data_numpy[:,0] - data_numpy[0,0])*1e-3 # aika sekunteina
    acc = data_numpy[:,1:4]  # Kiihtyvyys
    w = data_numpy[:, 4:7]*np.pi/180   # Kulmanopeus [rad/s]
    mag = data_numpy[:, 7:10] # Magneettikenttä

    return time, acc, w, mag

def LaskeAsento(w, acc, time, g_ref=(0., 0., 1.)):
                
    alpha = 0.90
    m = len(time)

    g_value = np.mean(la.norm(acc[0:200,:],axis=1),axis=0)
    g0 = g_value * np.array(g_ref)
    g1 = np.mean(acc[0:20,:], axis=0)
    dt = np.diff(time)

    # Lasketaan alkuasento kiihtyvyysdatan perusteella
    n = np.cross(g1, g0)/la.norm(np.cross(g1, g0))
    phi = np.arccos(np.dot(g1, g0)/(la.norm(g1)*la.norm(g0)))
    q_start = unit_quat(phi, n)

    # Lasketaan asentoa kuvaavat kiertokvaternionit
    q = np.array([q_start])
    q_last = q_start
    
    for i in range(m-1):
        # Lasketaan uusi asento kulmanopeuden perusteella
        n = w[i]/la.norm(w[i])
        phi = la.norm(w[i])*dt[i]
        dq = unit_quat(phi, n)
        q_w = quat_mult(q_last, dq)
    
        # Lasketaan uusi asento kiihtyvyysvektorin avulla
        n = np.cross(acc[i, :], g0)
        phi = np.arccos(np.dot(acc[i,:], g0)/(la.norm(acc[i,:])*la.norm(g0)))
        q_acc = unit_quat(phi, n)
        
        # Interpoloidaan kaksi asentokvaternionia
        q_last = alpha*q_w + (1-alpha)*q_acc
        q_last = q_last / quat_norm(q_last)
    
        q = np.concatenate((q, q_last.reshape((1,4))), axis=0)
        
    return q, g0

def NaytaAsentokulmat(time, q, title = 'Asentokulmat asteissa'):
    
    plt.figure(figsize = (12, 9))
    
    plt.subplot(3, 1, 1)
    plt.plot(time, np.arcsin(q[:,2])*2*180/np.pi, label='$\phi_y$')
    plt.title(title)
    plt.legend()
    plt.grid()
    
    plt.subplot(3, 1, 2)
    plt.plot(time, np.arcsin(q[:,3])*2*180/np.pi, label='$\phi_z$')
    plt.legend()
    plt.grid()
    
    plt.subplot(3, 1, 3)
    plt.plot(time, np.arcsin(q[:,1])*2*180/np.pi, label='$\phi_x$')
    plt.legend()
    plt.grid()
    
    plt.show()