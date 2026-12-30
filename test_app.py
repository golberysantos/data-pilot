from streamlit.testing.v1 import AppTest

def abrir():
    return AppTest.from_file("app.py", default_timeout=30).run()

def test_painel_mostra_os_valores_de_referencia():
    app = abrir()
    assert not app.exception
    assert [m.value for m in app.metric] == ["R$ 653.416,96", "295", "R$ 2.214,97"]

def test_filtro_de_categoria_muda_a_receita():
    app = abrir()
    categoria = app.selectbox[0].options[1]
    app.selectbox[0].select(categoria).run()
    assert not app.exception
    assert app.metric[0].value != "R$ 653.416,96"
