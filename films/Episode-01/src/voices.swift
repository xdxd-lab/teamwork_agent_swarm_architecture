import AVFoundation
import Foundation
let lines = try! String(contentsOfFile: CommandLine.arguments[1], encoding:.utf8).split(separator:"\n")
let synth = AVSpeechSynthesizer()
let folder = CommandLine.arguments.count > 2 ? CommandLine.arguments[2] : "audio"
let cast = ["07":"Reed","08":"Reed","10":"Sandy","11":"Eddy","12":"Eddy","14":"Sandy","15":"Eddy","16":"Reed","17":"Reed","19":"Reed","20":"Reed","26":"Eddy","27":"Reed","28":"Shelley"]
var idx = 0
var output: AVAudioFile?
var running = false
func advance(){
    if idx >= lines.count {exit(0)}
    let row = lines[idx].split(separator:"|").map(String.init)
    let identifier = cast[row[0]].map { "com.apple.eloquence.zh-TW."+($0) } ?? "com.apple.voice.compact.zh-TW.Meijia"
    guard let voice = AVSpeechSynthesisVoice(identifier:identifier) else {
        print("Voice unavailable", identifier)
        exit(2)
    }
    let utterance = AVSpeechUtterance(string: row[4])
    utterance.voice = voice
    utterance.rate = Float(row[2])!
    utterance.pitchMultiplier = Float(row[3])!
    let url = URL(fileURLWithPath:folder+"/"+row[0]+".caf")
    print(row[0],voice.identifier,row[4])
    idx += 1
    output = nil
    running = true
    synth.write(utterance){ buf in
        guard let pcm = buf as? AVAudioPCMBuffer else{return}
        if pcm.frameLength == 0 {
            if running {
                running = false
                output = nil
                DispatchQueue.main.asyncAfter(deadline:.now()+0.05) {advance()}
            }
        } else {
            if output == nil {output = try! AVAudioFile(forWriting:url, settings:pcm.format.settings)}
            try! output?.write(from:pcm)
        }
    }
}
advance()
RunLoop.main.run()
