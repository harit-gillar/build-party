import Foundation
import CoreImage
import CoreGraphics

// usage: qr <text> <out.svg> [L|M|Q|H]
let args = CommandLine.arguments
let msg = args[1]
let out = args[2]
let level = args.count > 3 ? args[3] : "M"

let f = CIFilter(name: "CIQRCodeGenerator")!
f.setValue(msg.data(using: .utf8), forKey: "inputMessage")
f.setValue(level, forKey: "inputCorrectionLevel")
let img = f.outputImage!
let ctx = CIContext()
let cg = ctx.createCGImage(img, from: img.extent)!
let w = cg.width, h = cg.height
var buf = [UInt8](repeating: 255, count: w * h)
let bctx = CGContext(data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w,
                     space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
bctx.interpolationQuality = .none
bctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))

// add a 3 module quiet zone on top of whatever CoreImage already includes
let q = 3
var path = ""
for y in 0..<h {
    var x = 0
    while x < w {
        if buf[y * w + x] < 128 {
            var run = 1
            while x + run < w && buf[y * w + x + run] < 128 { run += 1 }
            path += "M\(x + q) \(y + q)h\(run)v1h-\(run)z"
            x += run
        } else { x += 1 }
    }
}
let W = w + 2 * q, H = h + 2 * q
let svg = "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 \(W) \(H)' shape-rendering='crispEdges'><rect width='\(W)' height='\(H)' fill='#fff'/><path d='\(path)' fill='#000'/></svg>"
try! svg.write(toFile: out, atomically: true, encoding: .utf8)
print("modules \(w)x\(h)")
