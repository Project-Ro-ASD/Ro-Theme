// SPDX-License-Identifier: GPL-3.0-or-later
import QtCore
import QtQuick

Item {
    id: root
    width: 1920
    height: 1080

    // KSplash tarafından aşama bilgisi için doldurulur; animasyonda kullanılmaz
    property int stage: 0

    readonly property string cacheBase: {
        const loc = StandardPaths.writableLocation(StandardPaths.GenericCacheLocation).toString()
        if (!loc) {
            return ""
        }
        return (loc.startsWith("file://") ? loc : "file://" + loc) + "/ro-splash"
    }
    readonly property string cachedBgUrl: cacheBase ? cacheBase + "/background.jpg" : ""
    readonly property string cachedLogoUrl: cacheBase ? cacheBase + "/logo.png" : ""

    property bool bgFallback: cachedBgUrl === ""
    property bool logoFallback: cachedLogoUrl === ""
    property int frameIndex: 0

    // Giriş ekranı kapandıktan sonra ani parlama olmasın diye siyahtan yumuşak giriş
    opacity: 0.0
    Component.onCompleted: fadeIn.start()

    NumberAnimation {
        id: fadeIn
        target: root
        property: "opacity"
        from: 0.0
        to: 1.0
        duration: 450
        easing.type: Easing.OutCubic
    }

    // 1) Alt zemin: görsel yüklenene kadar ekranı kaplayan koyu taban rengi
    Rectangle {
        anchors.fill: parent
        color: "#071018"
    }

    // 2) Bulanık arka plan: önce önbellekteki hazırlanmış görsel, yoksa paket içi yedek
    Image {
        id: bgImage
        anchors.fill: parent
        source: root.bgFallback ? "wallpaper-blur.jpg" : root.cachedBgUrl
        fillMode: Image.PreserveAspectCrop
        cache: root.bgFallback
        smooth: true
        onStatusChanged: {
            if (!root.bgFallback && (status === Image.Error || status === Image.Null)) {
                root.bgFallback = true
            }
        }
    }

    // 3) Eski yedek arka plan kullanıldığında 25% karartma uygula
    Rectangle {
        anchors.fill: parent
        color: "#000000"
        opacity: 0.25
        visible: root.bgFallback
    }

    // 4) Açılış animasyonu: tek dokulu 10x9 sprite sayfasından kırpılmış 192x192 kare
    Item {
        id: logoClip
        anchors.centerIn: parent
        width: 192
        height: 192
        clip: true
        visible: logoSheet.status === Image.Ready

        Image {
            id: logoSheet
            x: -(root.frameIndex % 10) * 192
            y: -Math.floor(root.frameIndex / 10) * 192
            width: 1920
            height: 1728
            source: root.logoFallback ? "logo-sheet.png" : root.cachedLogoUrl
            asynchronous: true
            cache: root.logoFallback
            smooth: true
            onStatusChanged: {
                if (!root.logoFallback && (status === Image.Error || status === Image.Null)) {
                    root.logoFallback = true
                }
            }
        }
    }

    Timer {
        interval: 33
        running: logoSheet.status === Image.Ready
        repeat: true
        onTriggered: {
            root.frameIndex = (root.frameIndex + 1) % 86
        }
    }
}
