// Isolated AppKit target for the MiniSkydive example. No other windows receive input.
import AppKit

final class Probe: NSView {
    private var stage = 0
    private let slots = [[2, 0], [0, 1], [1, 2]][Int(CommandLine.arguments[1])!]
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }

    private func box(_ index: Int) -> NSRect {
        NSRect(x: 30 + 150 * index, y: 70, width: 120, height: 100)
    }

    override func draw(_ dirtyRect: NSRect) {
        NSColor.white.setFill()
        bounds.fill()
        let complete = stage == slots.count
        let title = complete ? "COMPLETE" : "STEP \(stage + 1) OF 2"
        (title as NSString).draw(at: NSPoint(x: 24, y: 196), withAttributes: [
            .font: NSFont.boldSystemFont(ofSize: 22), .foregroundColor: NSColor.black
        ])
        for i in 0..<3 {
            let active = stage == 0 ? NSColor.systemRed : NSColor.systemBlue
            let color = complete ? NSColor.systemGreen : (slots[stage] == i ? active : .lightGray)
            color.setFill()
            NSBezierPath(roundedRect: box(i), xRadius: 12, yRadius: 12).fill()
        }
    }

    override func mouseDown(with event: NSEvent) {
        print("down")
        fflush(stdout)
    }

    override func mouseUp(with event: NSEvent) {
        let p = convert(event.locationInWindow, from: nil)
        let hit = stage < slots.count && box(slots[stage]).contains(p)
        if hit {
            stage += 1
            needsDisplay = true
            displayIfNeeded()
        }
        print("up \(p.x) \(p.y) \(hit ? "hit" : "miss") \(stage)")
        fflush(stdout)
    }
}

let app = NSApplication.shared
app.setActivationPolicy(.accessory)
let window = NSWindow(contentRect: NSRect(x: 120, y: 120, width: 480, height: 240),
                      styleMask: [.borderless], backing: .buffered, defer: false)
window.title = "AUV MiniSkydive probe"
window.contentView = Probe(frame: window.contentView!.bounds)
window.orderFrontRegardless()
window.displayIfNeeded()
print(window.windowNumber)
fflush(stdout)
DispatchQueue.main.asyncAfter(deadline: .now() + 180) { app.terminate(nil) }
app.run()
