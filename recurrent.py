# free signals: https://194-242-56-10.sslip.io/m/gh
"""Optional CPU LSTM with normalization fit separately at each forecast origin."""
import numpy as np
import torch
from torch import nn


def forecast(y,horizon):
    torch.manual_seed(9)
    scale=max(float(y.std()),1.)
    center=float(y.mean())
    series=torch.tensor((y-center)/scale,dtype=torch.float32)
    windows=series.unfold(0,29,1)
    net=nn.LSTM(1,16,batch_first=True)
    head=nn.Linear(16,1)
    optimizer=torch.optim.Adam([*net.parameters(),*head.parameters()],lr=.018)

    def step(x):
        output,_=net(x.unsqueeze(-1))
        return head(output[:,-1]).squeeze(-1)

    for _ in range(20):
        for batch in windows.split(128):
            optimizer.zero_grad()
            loss=nn.functional.mse_loss(step(batch[:,:28]),batch[:,28])
            loss.backward()
            optimizer.step()
    with torch.no_grad():
        for _ in range(horizon):
            series=torch.cat([series,step(series[-28:].reshape(1,-1))])
    return np.maximum(0,series[-horizon:].numpy()*scale+center)
