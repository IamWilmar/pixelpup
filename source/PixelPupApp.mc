import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

// No WatchFaceDelegate: this face deliberately does no per-second partial
// updates (battery), so there is no power budget to exceed.
class PixelPupApp extends Application.AppBase {

    function initialize() {
        AppBase.initialize();
    }

    function getInitialView() as [Views] or [Views, InputDelegates] {
        return [new PixelPupView()];
    }
}
