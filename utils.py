import cv2
import datetime
import os

def cameraIndexes(n):
    # checks the first 10 indexes.
    arr = []
    index = 0
    while index < n:
        cap = cv2.VideoCapture(index)
        if cap.read()[0]:
            width = cap.get(cv2.CAP_PROP_FRAME_WIDTH) # Frame Width
            height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT) # Frame Height
            fps = cap.get(cv2.CAP_PROP_FPS) 
            print('camera ' + str(index) + ' width: ' + str(width) + ', height: ' + str(height) + ', fps: ' + str(fps))
            arr.append(index)
            cap.release()
        index += 1
    return arr


def setCameras(cameras, cameraWidth, cameraHeight, cameraFPS, vcap, cameraNum, hdScale):
    for i in range(cameraNum):
        print(cameras[i], cameraWidth*hdScale[i], cameraHeight*hdScale[i])
        vcap[i]=cv2.VideoCapture(cameras[i])
        vcap[i].set(cv2.CAP_PROP_FPS, cameraFPS)
        vcap[i].set(cv2.CAP_PROP_FRAME_WIDTH, cameraWidth*hdScale[i])
        vcap[i].set(cv2.CAP_PROP_FRAME_HEIGHT, cameraHeight*hdScale[i])
    return vcap


def releaseCameras(vcap, cameraNum):
    for i in range(cameraNum):
        vcap[i].release()


def startRecord(recodeFlag, fourcc, cameraWidth, cameraHeight, hdScale,
    index, margin, upMargin, cameraFPS, videoRecoders, cameraNum, numCols, cameraSize,
    recordingStamp=None, outputDir="outputs"):
    # global frames, frame, debugFrame, index, videoRecoders
    if recodeFlag:
        return (recodeFlag, videoRecoders)
    now = recordingStamp or datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    numRows = (cameraNum + numCols - 1) // numCols
    frameSize = (
        int(cameraSize[0] * numCols + 2 * margin),
        int(cameraSize[1] * numRows + margin + upMargin),
    )
    filename = os.path.join(outputDir, 'FS'+now+'.avi')
    videoRecoders[0] = cv2.VideoWriter(filename, fourcc, cameraFPS, frameSize)
    for i in range(cameraNum):
        filename = os.path.join(outputDir, 'F'+str(i)+now+'.avi')
        frameSize = (int(cameraWidth*hdScale[i]), int(cameraHeight*hdScale[i]))
        videoRecoders[i+1] = cv2.VideoWriter(filename, fourcc, cameraFPS, frameSize)
    videoRecoders[cameraNum+1] = None
    if 0 <= index < cameraNum:
        filename = os.path.join(outputDir, 'Z'+str(index)+now+'.avi')
        videoRecoders[cameraNum+1] = cv2.VideoWriter(filename, fourcc, cameraFPS, (cameraWidth, cameraHeight))
    recodeFlag = True
    print('start save frame videos ...')       
    return (recodeFlag, videoRecoders)


def saveRecord(videoRecoders, frames, frame, debugFrame, index, cameraNum):
    #global frames, frame, debugFrame, index, recodeFlag, videoRecoders
    videoRecoders[0].write(frames)
    for i in range(cameraNum):
        videoRecoders[i+1].write(frame[i])
    if 0 <= index < cameraNum:
        videoRecoders[cameraNum+1].write(debugFrame[index])


def endRecord(recodeFlag, videoRecoders, cameraNum):
    # global recodeFlag, videoRecoders
    if not recodeFlag:
        return
    videoRecoders[0].release()
    for i in range(cameraNum):
        videoRecoders[i+1].release()
    if videoRecoders[cameraNum+1] is not None:
        videoRecoders[cameraNum+1].release()
    recodeFlag = False
    print('saved frame videos ...')       
    return recodeFlag


def saveFrames(index, frames, frame, debugFrame, cameraNum):
    # global frames, frame, debugFrame, index
    now = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    cv2.imwrite('.\outputs\\FS'+now+'.jpg', frames)
    for i in range(cameraNum):
        cv2.imwrite('.\outputs\\F'+str(i)+now+'.jpg', frame[i])
    if 0 <= index < cameraNum:
        cv2.imwrite('.\outputs\\Z'+str(index)+now+'.jpg', debugFrame[index])
    print('save frames ...')       


def debugFrameProcess(zoom, cameraWidth, cameraHeight, image, x, y, scale):
    # global zoom, cameraWidth, cameraHeight
    thickness = 2
    binWidth = int(cameraWidth*scale/zoom)
    binHeight = int(cameraHeight*scale/zoom)
    for i in range(zoom):
        cv2.line(image, (i*binWidth, 0), (i*binWidth, cameraHeight*scale), (0, 255, 0), thickness*scale) 
        cv2.line(image, (0, i*binHeight), (cameraWidth*scale, i*binHeight), (0, 255, 0), thickness*scale)
    cv2.rectangle(image, (x*binWidth, y*binHeight), ((x+1)*binWidth, (y+1)*binHeight), (255, 0, 255), thickness*scale)
    return image

    ret, frame, frames, debugFrame = utils.readFrames(ret, frame, hdScale, vcap, index, frames, 
        cameraNum, debugFrame, numCols, cameraSize, margin, upMargin, x, y, recodeFlag, videoRecoders)


def readFrames(ret, frame, hdScale, vcap, index, frames, cameraNum, debugFrame, 
    numCols, cameraSize, margin, upMargin, zoom, cameraWidth, cameraHeight, x, y, recodeFlag, videoRecoders):
    # global ret, frame, scale, vcap, index, frames, cameraNum, debugFrame, x, y
    for i in range(cameraNum):
        ret[i], frame[i] = vcap[i].read()
        if ret[i]:
            row = int(i/numCols)
            col = int(i%numCols)

            if index == i:
                debugFrame[i] = debugFrameProcess(zoom, cameraWidth, cameraHeight, frame[i].copy(), x, y, hdScale[i])
            else:    
                debugFrame[i] = frame[i]
                
            resizedFrame = cv2.resize(debugFrame[i], cameraSize, interpolation=cv2.INTER_LINEAR)

            frames[row*cameraSize[1]+upMargin:(row+1)*cameraSize[1]+upMargin, 
                col*cameraSize[0]+margin:(col+1)*cameraSize[0]+margin] = resizedFrame 

    frames[0:upMargin, margin:cameraSize[0]*numCols+margin] = 255 

    # if recodeFlag == True:
    #    saveRecord(videoRecoders, frames, frame, debugFrame, index)
    return (ret, frame, frames, debugFrame)    


def zoomProcess(index, zoom, cameraWidth, cameraHeight, ret, frame, zoomedFrame, x, y, scale, cameraNum):
    # global index, zoom, cameraWidth, cameraHeight
    # global frame, zoomedFrame
    binWidth = int(cameraWidth*scale/zoom)
    binHeight = int(cameraHeight*scale/zoom)
    if 0 <= index < cameraNum and ret[index]:
        if zoom > 1:
            zoomedFrame = frame[index][y*binHeight:(y+1)*binHeight, x*binWidth:(x+1)*binWidth]
        else :
            zoomedFrame = frame[index]
        return (True, zoomedFrame)    
    return (False, zoomedFrame)        


def informMessage(mouseX, mouseY, cameraSize, margin, upMargin,
    org, font, fontScale, color, thickness, lineType, frames, x, y, index, zoom,
    mouseFlags, numCols, cameraNum):
    # global frames, x, y, index, zoom, mouseFlags
    tx = mouseX-margin
    ty = mouseY-upMargin
    if tx >= 0 and ty >= 0:
        col = int(tx/cameraSize[0])
        row = int(ty/cameraSize[1])
        selectedIndex = row * numCols + col
        if col < numCols and selectedIndex < cameraNum:
            index = selectedIndex
            x = int((tx % cameraSize[0]) / (cameraSize[0] / zoom))
            y = int((ty % cameraSize[1]) / (cameraSize[1] / zoom))
    text = str(cameraNum)+"Cameras quit:esc or q key (x(q/w),y(e/r)):("+str(x)+","+str(y)+") index:"+str(index)+" zoom(z/x):"+str(zoom)
    text = text+ " save images(c) video+audio:save(s)/end(a)"
    text = text+ " mouse("+str(tx)+","+str(ty)+")-("+str(x)+","+str(y)+") "+str(mouseFlags)+" - dongseo univ."
    cv2.putText(frames, text, org, font, fontScale, color, thickness, lineType)                
    cv2.circle(frames, (mouseX, mouseY), 8, (255, 0, 0), 2)
    return (index, frames, x, y)


