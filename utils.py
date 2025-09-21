import os
from scipy.io.wavfile import write as wavwrite
import numpy as np
import sounddevice as sd


#--------------------------
def record(testsignal,fs,inputChannels,outputChannels):

    sd.default.samplerate = fs
    sd.default.dtype = 'float32'
    print("Input channels:",  inputChannels)
    print("Output channels:", outputChannels)

    # Start the recording
    recorded = sd.playrec(testsignal, samplerate=fs, input_mapping = inputChannels,output_mapping = outputChannels)
    sd.wait()

    return recorded


#--------------------------
def saverecording(RIR, RIRtoSave, testsignal, recorded, fs, base_output_dir=None):

    if base_output_dir is None:
        base_output_dir = os.path.join(os.getcwd(), 'recorded')
    else:
        base_output_dir = os.path.abspath(base_output_dir)
        base_output_dir = os.path.join(base_output_dir, 'recorded')

    dirflag = False
    counter = 1
    dirname = os.path.join(base_output_dir, f'newrir{counter}')
    while not dirflag:
        if os.path.exists(dirname):
            counter += 1
            dirname = os.path.join(base_output_dir, f'newrir{counter}')
        else:
            os.makedirs(dirname, exist_ok=True)
            dirflag = True

    # Saving the RIRs and the captured signals
    np.save(os.path.join(dirname, 'RIR.npy'), RIR)
    np.save(os.path.join(dirname, 'RIRac.npy'), RIRtoSave)
    wavwrite(os.path.join(dirname, 'sigtest.wav'), fs, testsignal)

    for idx in range(recorded.shape[1]):
        wavwrite(os.path.join(dirname, f'sigrec{idx+1}.wav'), fs, recorded[:, idx])
        wavwrite(os.path.join(dirname, f'RIR{idx+1}.wav'), fs, RIR[:, idx])

    # Save in the recorded/lastRecording for a quick check
    last_rec_dir = os.path.join(base_output_dir, 'lastRecording')
    os.makedirs(last_rec_dir, exist_ok=True)
    np.save(os.path.join(last_rec_dir, 'RIR.npy'), RIR)
    np.save(os.path.join(last_rec_dir, 'RIRac.npy'), RIRtoSave)
    wavwrite(os.path.join(last_rec_dir, 'sigtest.wav'), fs, testsignal)
    for idx in range(recorded.shape[1]):
        wavwrite(os.path.join(last_rec_dir, f'sigrec{idx+1}.wav'), fs, recorded[:, idx])
        wavwrite(os.path.join(last_rec_dir, f'RIR{idx+1}.wav'), fs, RIR[:, idx])

    print('Success! Recording saved in directory ' + dirname)
