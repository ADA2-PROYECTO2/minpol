import webview

from controlador.controller import Api

if __name__ == "__main__":
    webview.create_window("MinPol", "vista/index.html", js_api=Api())
    webview.start()
