// Reads a screen film, to time an app the way a person sees it. macOS only.
//
//   swiftc -O film.swift -o film
//   film changes VIDEO [LEVEL]             when the picture changed, and for how long (LEVEL: 0-255, default 6)
//   film shots VIDEO FOLDER WIDTH 1.2,3.4  saves the pictures at these seconds
//
// The times are the film's own. A change that starts at 3.55 and ends at 4.38 took 0.83 s.
import AVFoundation
import AppKit

func fail(_ text: String) -> Never { FileHandle.standardError.write((text + "\n").data(using: .utf8)!); exit(2) }
let a = CommandLine.arguments
guard a.count >= 3, ["changes", "shots"].contains(a[1]) else { fail("usage: film changes VIDEO [LEVEL] | film shots VIDEO FOLDER WIDTH SECONDS,SECONDS") }
let asset = AVURLAsset(url: URL(fileURLWithPath: a[2]))
guard let track = asset.tracks(withMediaType: .video).first else { fail("no video in \(a[2])") }

if a[1] == "shots" {
  guard a.count == 6, let width = Int(a[4]) else { fail("usage: film shots VIDEO FOLDER WIDTH SECONDS,SECONDS") }
  try? FileManager.default.createDirectory(atPath: a[3], withIntermediateDirectories: true)
  let g = AVAssetImageGenerator(asset: asset)
  g.appliesPreferredTrackTransform = true
  g.requestedTimeToleranceBefore = .zero; g.requestedTimeToleranceAfter = .zero
  g.maximumSize = CGSize(width: width, height: 0)
  for s in a[5].split(separator: ",").compactMap({ Double($0) }) {
    guard let i = try? g.copyCGImage(at: CMTime(seconds: s, preferredTimescale: 60000), actualTime: nil) else { print("no picture at \(s) s"); continue }
    let file = a[3] + String(format: "/%07.3f.png", s)
    try! NSBitmapImageRep(cgImage: i).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: file)); print(file)
  }
  exit(0)
}

let level = a.count > 3 ? Float(a[3]) ?? 6 : 6
guard let reader = try? AVAssetReader(asset: asset) else { fail("cannot read \(a[2])") }
let out = AVAssetReaderTrackOutput(track: track, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
out.alwaysCopiesSampleData = false
reader.add(out); reader.startReading()
let W = 48
var last: [Float] = [], n = 0, black = 0, end = 0.0
var change: (from: Double, to: Double, most: Float, frames: Int)?
func tell() { if let c = change { print(String(format: "%8.3f - %8.3f s   took %6.0f ms   strongest %3.0f   pictures %d", c.from, c.to, (c.to - c.from) * 1000, c.most, c.frames)) }; change = nil }
var before = 0.0
while let s = out.copyNextSampleBuffer() {
  guard let p = CMSampleBufferGetImageBuffer(s) else { continue }
  let t = CMTimeGetSeconds(CMSampleBufferGetPresentationTimeStamp(s))
  CVPixelBufferLockBaseAddress(p, .readOnly)
  let w = CVPixelBufferGetWidth(p), h = CVPixelBufferGetHeight(p), r = CVPixelBufferGetBytesPerRow(p)
  let b = CVPixelBufferGetBaseAddress(p)!.assumingMemoryBound(to: UInt8.self), H = max(1, W * h / w)
  var now = [Float](repeating: 0, count: W * H)  // the picture in coarse blocks, so noise does not count
  for y in 0..<H { for x in 0..<W {
    var v: Float = 0
    for j in 0..<5 { for i in 0..<5 {
      let q = b + (y * h + h * (2 * j + 1) / 10) / H * r + (x * w + w * (2 * i + 1) / 10) / W * 4
      v += 0.114 * Float(q[0]) + 0.587 * Float(q[1]) + 0.299 * Float(q[2])
    } }
    now[y * W + x] = v / 25
  } }
  CVPixelBufferUnlockBaseAddress(p, .readOnly)
  if now.reduce(0, +) / Float(now.count) < 4 { black += 1 }
  if !last.isEmpty {
    let most = zip(now, last).reduce(Float(0)) { max($0, abs($1.0 - $1.1)) }
    if most >= level {
      if let c = change, t - c.to > 0.25 { tell() }
      if let c = change { change = (c.from, t, max(c.most, most), c.frames + 1) } else { change = (before, t, most, 1) }
    }
  }
  last = now; before = t; end = t; n += 1
}
tell()
print(String(format: "%d pictures in %.1f s", n, end))
if n > 0, black * 2 > n { print("Warning: most of the film is black. Look at a picture of it before trusting any of these times.") }
