import Foundation
import Vision
import CoreGraphics
import ImageIO
// usage: qrread <image>...   prints every QR payload found in each image
for p in CommandLine.arguments.dropFirst() {
    guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: p) as CFURL, nil),
          let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { print("\(p): cannot read"); continue }
    let req = VNDetectBarcodesRequest()
    req.symbologies = [.qr]
    try? VNImageRequestHandler(cgImage: img, options: [:]).perform([req])
    let res = (req.results ?? [])
    if res.isEmpty { print("\((p as NSString).lastPathComponent): NO QR FOUND") }
    for r in res.sorted(by: { $0.boundingBox.minX < $1.boundingBox.minX }) {
        print("\((p as NSString).lastPathComponent): \(r.payloadStringValue ?? "?")  [x=\(String(format: "%.2f", r.boundingBox.minX)) w=\(String(format: "%.2f", r.boundingBox.width))]")
    }
}
