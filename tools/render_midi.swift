// Render a MIDI file to a wav with the system's built-in General MIDI sound bank, in exact MIDI time (offline).
// The wav file is closed (the AVAudioFile released) before the process exits, so that soundfile reads the whole file.
// usage: render_midi <in.mid> <out.wav> [sound bank .dls/.sf2]
import AVFoundation
import AudioToolbox

let args = CommandLine.arguments
guard args.count >= 3 else { print("usage: render_midi <in.mid> <out.wav> [bank]"); exit(2) }
let midiURL = URL(fileURLWithPath: args[1]), outURL = URL(fileURLWithPath: args[2])
let bankPath = args.count > 3 ? args[3] : "/System/Library/Components/CoreAudio.component/Contents/Resources/gs_instruments.dls"
let sr = 44100.0
let engine = AVAudioEngine()
let format = AVAudioFormat(standardFormatWithSampleRate: sr, channels: 2)!
let desc = AudioComponentDescription(componentType: kAudioUnitType_MusicDevice, componentSubType: kAudioUnitSubType_MIDISynth,
                                     componentManufacturer: kAudioUnitManufacturer_Apple, componentFlags: 0, componentFlagsMask: 0)
let synth = AVAudioUnitMIDIInstrument(audioComponentDescription: desc)
engine.attach(synth)
engine.connect(synth, to: engine.mainMixerNode, format: format)
var bank = URL(fileURLWithPath: bankPath) as CFURL
var st = AudioUnitSetProperty(synth.audioUnit, AudioUnitPropertyID(kMusicDeviceProperty_SoundBankURL), kAudioUnitScope_Global, 0, &bank, UInt32(MemoryLayout<CFURL>.size))
if st != noErr { print("sound bank not loaded: \(st)"); exit(1) }
try engine.enableManualRenderingMode(.offline, format: format, maximumFrameCount: 4096)
let seq = AVAudioSequencer(audioEngine: engine)
try seq.load(from: midiURL, options: [])
var length = 0.0
for t in seq.tracks { t.destinationAudioUnit = synth; length = max(length, t.lengthInSeconds) }
try engine.start()
// preload every program the file uses (the synth does not load instruments on a program change while rendering)
var on: UInt32 = 1, off: UInt32 = 0
AudioUnitSetProperty(synth.audioUnit, AudioUnitPropertyID(kAUMIDISynthProperty_EnablePreload), kAudioUnitScope_Global, 0, &on, 4)
if let data = try? Data(contentsOf: midiURL) {
    let b = [UInt8](data); var i = 0
    while i + 1 < b.count { if b[i] & 0xF0 == 0xC0 && b[i + 1] < 128 { synth.sendProgramChange(b[i + 1], onChannel: b[i] & 0x0F) }; i += 1 }
}
AudioUnitSetProperty(synth.audioUnit, AudioUnitPropertyID(kAUMIDISynthProperty_EnablePreload), kAudioUnitScope_Global, 0, &off, 4)
seq.prepareToPlay()
try seq.start()
var file: AVAudioFile? = try AVAudioFile(forWriting: outURL, settings: [AVFormatIDKey: kAudioFormatLinearPCM, AVSampleRateKey: sr, AVNumberOfChannelsKey: 2, AVLinearPCMBitDepthKey: 16, AVLinearPCMIsFloatKey: false])
let buf = AVAudioPCMBuffer(pcmFormat: engine.manualRenderingFormat, frameCapacity: engine.manualRenderingMaximumFrameCount)!
let total = AVAudioFramePosition((length + 3.0) * sr)
while engine.manualRenderingSampleTime < total {
    let n = AVAudioFrameCount(min(4096, total - engine.manualRenderingSampleTime))
    let status = try engine.renderOffline(n, to: buf)
    if status == .success { try file!.write(from: buf) } else { print("render status \(status.rawValue)"); break }
}
file = nil  // AVAudioFile has no close(): releasing it finalizes the header
seq.stop(); engine.stop()
print(String(format: "rendered %.1f s (MIDI length %.1f s)", Double(engine.manualRenderingSampleTime) / sr, length))
