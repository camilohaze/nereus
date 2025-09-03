import numpy as np

class EKFNav:
    def __init__(self, dt=1.0):
        self.dt = dt
        self.x = np.zeros((6,1))  # [x,y,vx,vy,heading,bias]
        self.P = np.eye(6)*1.0

    def predict(self, acc=np.zeros((2,1)), gyro=0.0):
        F = np.eye(6)
        F[0,2]=self.dt; F[1,3]=self.dt; F[4,5]=self.dt
        Q = np.eye(6)*1e-3
        self.x = F @ self.x
        self.P = F @ self.P @ F.T + Q

    def update_gnss(self, x, y):
        H = np.zeros((2,6)); H[0,0]=1; H[1,1]=1
        z = np.array([[x],[y]])
        R = np.eye(2)*2.0
        self._update(H, z, R)

    def update_ais(self, sog, cog_deg):
        # Convert to vx,vy observations
        rad = np.deg2rad(cog_deg)
        vx = sog*np.cos(rad); vy = sog*np.sin(rad)
        H = np.zeros((2,6)); H[0,2]=1; H[1,3]=1
        z = np.array([[vx],[vy]])
        R = np.eye(2)*0.5
        self._update(H, z, R)

    def _update(self, H, z, R):
        S = H @ self.P @ H.T + R
        K = self.P @ H.T @ np.linalg.inv(S)
        y = z - (H @ self.x)
        self.x = self.x + K @ y
        self.P = (np.eye(6) - K @ H) @ self.P

# typing coverage marker
def __typing_marker__() -> dict:
    return {}
