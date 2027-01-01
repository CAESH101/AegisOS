import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    id: presentation

    Rectangle {
        anchors.fill: parent
        color: "#0b0f19"
    }

    Timer {
        interval: 8000
        running: true
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    Slide {
        centeredText: "Welcome to Aegis OS\nPerformance-tuned Arch Linux with zero bloatware."
    }

    Slide {
        centeredText: "Smooth Frame Pacing\nCustom performance kernel, sched_ext CPU scheduling, and 12 GiB shader caches."
    }

    Slide {
        centeredText: "Privacy Without Compromise\nMullvad Browser, UFW default-deny firewall, and encrypted DNS out of the box."
    }
}
