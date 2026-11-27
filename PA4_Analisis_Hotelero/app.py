
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------------------------
# PA4 - ANALISIS DE DATOS HOTELEROS
# --------------------------------------------------

st.set_page_config(
    page_title='PA4 | Analisis hotelero',
    layout='wide'
)

BASE = Path(__file__).parent / 'data'

# --------------------------------------------------
# 1. CARGA DE DATOS
# --------------------------------------------------

@st.cache_data
def cargar_datos():

    reservas = pd.read_csv(BASE / 'reservas.csv')
    cambios = pd.read_csv(BASE / 'moneyExhange.csv')

    geo = pd.read_csv(
        BASE / 'Geography.txt',
        encoding='utf-16'
    )

    monedas = pd.read_csv(
        BASE / 'Currency.txt',
        encoding='utf-16'
    )

    # Se utiliza el archivo de fechas disponible
    if (BASE / 'Date.xlsx').exists():
        fechas = pd.read_excel(BASE / 'Date.xlsx')
    else:
        fechas = pd.read_excel(BASE / 'Date.xls')

    # Integracion de reservas
    reservas = reservas.merge(
        geo[['GeographyKey', 'SpanishCountryRegionName']],
        on='GeographyKey',
        how='left'
    )

    reservas = reservas.merge(
        monedas[['CurrencyKey', 'CurrencyAlternateKey', 'CurrencyName']],
        on='CurrencyKey',
        how='left'
    )

    # Integracion de cambios de moneda
    cambios = cambios.merge(
        geo[['GeographyKey', 'SpanishCountryRegionName']],
        on='GeographyKey',
        how='left'
    )

    cambios = cambios.merge(
        monedas[['CurrencyKey', 'CurrencyAlternateKey', 'CurrencyName']],
        on='CurrencyKey',
        how='left'
    )

    cambios = cambios.merge(
        fechas[['DateKey', 'FullDateAlternateKey', 'CalendarYear', 'SpanishMonthName']],
        on='DateKey',
        how='left'
    )

    cambios['Fecha'] = pd.to_datetime(
        cambios['FullDateAlternateKey']
    )

    return reservas, cambios, geo, monedas, fechas


reservas, cambios, geo, monedas, fechas = cargar_datos()

# --------------------------------------------------
# 2. DISEÑO
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(145deg, #101018 0%, #191323 55%, #101018 100%);
    color: #F4F0FA;
}

[data-testid="stSidebar"] {
    background-color: #15121D;
    border-right: 1px solid #642D50;
}

h1, h2, h3 {
    color: #F4F0FA;
}

[data-testid="stMetric"] {
    background-color: #211A2B;
    border: 1px solid #55304E;
    padding: 16px;
    border-radius: 10px;
}

.stAlert {
    background-color: #211A2B;
}

</style>
""", unsafe_allow_html=True)


def estilo_grafico(fig):

    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor='#191323',
        plot_bgcolor='#191323',
        font=dict(
            color='#F4F0FA',
            family='Arial'
        ),
        title_font=dict(
            size=18,
            color='#F4F0FA'
        ),
        colorway=['#D94675', '#8B5CF6', '#F59E0B', '#38BDF8'],
        margin=dict(l=20, r=20, t=60, b=20)
    )

    return fig


# --------------------------------------------------
# 3. TITULO Y NAVEGACION
# --------------------------------------------------

st.title('PA4 | Analisis de datos hoteleros')

st.caption(
    'Vamos a revisar las reservas del hotel y las operaciones de cambio de moneda.'
)

with st.sidebar:

    st.title('NAVEGACION')

    seccion = st.radio(
        'Selecciona una seccion',
        [
            'Resumen de reservas',
            'Canales y habitaciones',
            'Paises y estadias',
            'Cambio de moneda'
        ]
    )


# --------------------------------------------------
# SECCION 1: RESUMEN DE RESERVAS
# --------------------------------------------------

if seccion == 'Resumen de reservas':

    st.header('Resumen de reservas')

    total_reservas = reservas['id_reserva'].count()

    canceladas = reservas[
        reservas['cancelo_reserva'] == 'Si'
    ]['id_reserva'].count()

    no_canceladas = reservas[
        reservas['cancelo_reserva'] == 'No'
    ]['id_reserva'].count()

    clientes = reservas['id_cliente'].nunique()

    # Indicadores
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        'Reservas registradas',
        f'{total_reservas:,}'
    )

    col2.metric(
        'Reservas canceladas',
        f'{canceladas:,}',
        f'{canceladas / total_reservas:.2%}'
    )

    col3.metric(
        'Reservas no canceladas',
        f'{no_canceladas:,}',
        f'{no_canceladas / total_reservas:.2%}'
    )

    col4.metric(
        'Clientes identificados',
        f'{clientes:,}'
    )

    # Grafico de estados
    st.subheader('Reservas canceladas y no canceladas')

    estado = pd.DataFrame({
        'Estado': ['No cancelada', 'Cancelada'],
        'Cantidad': [no_canceladas, canceladas]
    })

    figura_estado = px.pie(
        estado,
        names='Estado',
        values='Cantidad',
        title='Distribucion de las reservas',
        hole=0.4
    )

    figura_estado = estilo_grafico(figura_estado)

    st.plotly_chart(
        figura_estado,
        use_container_width=True
    )

    st.write(
        f'Como podemos ver, de las {total_reservas:,} reservas registradas, '
        f'{canceladas:,} fueron canceladas y {no_canceladas:,} no figuran como canceladas. '
        f'O sea, el {no_canceladas / total_reservas:.2%} de las reservas no aparece como cancelado.'
    )

    st.info(
        'Ojo: una reserva no cancelada no significa necesariamente que el cliente haya llegado. '
        'Para saber las llegadas reales y calcular No Show necesitamos los datos de check-in.'
    )


# --------------------------------------------------
# SECCION 2: CANALES Y HABITACIONES
# --------------------------------------------------

elif seccion == 'Canales y habitaciones':

    st.header('Canales y tipos de habitacion')

    # Reservas por canal
    st.subheader('¿Por donde se realizan mas reservas?')

    canales = reservas.groupby(
        'canal_reserva'
    )['id_reserva'].count().reset_index()

    canales.columns = ['Canal', 'Reservas']

    # Cancelaciones por canal
    cancelaciones_canal = reservas[
        reservas['cancelo_reserva'] == 'Si'
    ]

    cancelaciones_canal = cancelaciones_canal.groupby(
        'canal_reserva'
    )['id_reserva'].count().reset_index()

    cancelaciones_canal.columns = ['Canal', 'Cancelaciones']

    canales = canales.merge(
        cancelaciones_canal,
        on='Canal',
        how='left'
    )

    canales['Cancelaciones'] = canales['Cancelaciones'].fillna(0)

    canales['Tasa de cancelacion (%)'] = (
        canales['Cancelaciones'] / canales['Reservas'] * 100
    ).round(2)

    canales = canales.sort_values(
        'Reservas',
        ascending=False
    )

    figura_canales = px.bar(
        canales,
        x='Canal',
        y='Reservas',
        title='Cantidad de reservas por canal',
        text='Reservas'
    )

    figura_canales = estilo_grafico(figura_canales)

    st.plotly_chart(
        figura_canales,
        use_container_width=True
    )

    canal_principal = canales.iloc[0]

    st.write(
        f"Como podemos ver, el canal {canal_principal['Canal']} "
        f"es el que tiene mas reservas, con {int(canal_principal['Reservas']):,}. "
        f"O sea, es el canal que mas utilizan los clientes para realizar sus reservas."
    )

    # Tasa de cancelacion
    st.subheader('¿En que canal se cancelan mas reservas proporcionalmente?')

    figura_cancelaciones = px.bar(
        canales.sort_values(
            'Tasa de cancelacion (%)',
            ascending=False
        ),
        x='Canal',
        y='Tasa de cancelacion (%)',
        title='Porcentaje de cancelacion por canal',
        text='Tasa de cancelacion (%)'
    )

    figura_cancelaciones = estilo_grafico(figura_cancelaciones)

    st.plotly_chart(
        figura_cancelaciones,
        use_container_width=True
    )

    canal_mayor_tasa = canales.sort_values(
        'Tasa de cancelacion (%)',
        ascending=False
    ).iloc[0]

    canal_mayor_cantidad = canales.sort_values(
        'Cancelaciones',
        ascending=False
    ).iloc[0]

    st.write(
        f"El canal con mayor porcentaje de cancelacion es "
        f"{canal_mayor_tasa['Canal']}, con "
        f"{canal_mayor_tasa['Tasa de cancelacion (%)']:.2f}%. "
        f"Por otro lado, {canal_mayor_cantidad['Canal']} tiene la mayor cantidad "
        f"de cancelaciones, con {int(canal_mayor_cantidad['Cancelaciones']):,}. "
        f"O sea, no estamos hablando exactamente de lo mismo: uno mide porcentaje "
        f"y el otro cantidad."
    )

    st.dataframe(
        canales,
        use_container_width=True,
        hide_index=True
    )

    # Habitaciones
    st.subheader('¿Que tipo de habitacion se reserva mas?')

    habitaciones = reservas.groupby(
        'tipo_habitacion'
    )['id_reserva'].count().reset_index()

    habitaciones.columns = ['Tipo de habitacion', 'Reservas']

    habitaciones = habitaciones.sort_values(
        'Reservas',
        ascending=False
    )

    figura_habitaciones = px.bar(
        habitaciones,
        x='Tipo de habitacion',
        y='Reservas',
        title='Reservas por tipo de habitacion',
        text='Reservas'
    )

    figura_habitaciones = estilo_grafico(figura_habitaciones)

    st.plotly_chart(
        figura_habitaciones,
        use_container_width=True
    )

    habitacion_principal = habitaciones.iloc[0]

    st.write(
        f"Digamos que queremos identificar cual es la habitacion mas solicitada. "
        f"En este caso, la categoria {habitacion_principal['Tipo de habitacion']} "
        f"ocupa el primer lugar, con "
        f"{int(habitacion_principal['Reservas']):,} reservas."
    )


# --------------------------------------------------
# SECCION 3: PAISES Y ESTADIAS
# --------------------------------------------------

elif seccion == 'Paises y estadias':

    st.header('Paises y estadias')

    # Paises
    st.subheader('¿De donde vienen los clientes?')

    paises = reservas.groupby(
        'SpanishCountryRegionName'
    )['id_reserva'].count().reset_index()

    paises.columns = ['Pais', 'Reservas']

    paises = paises.sort_values(
        'Reservas',
        ascending=False
    ).head(10)

    figura_paises = px.bar(
        paises,
        x='Pais',
        y='Reservas',
        title='Diez paises con mas reservas',
        text='Reservas'
    )

    figura_paises = estilo_grafico(figura_paises)

    st.plotly_chart(
        figura_paises,
        use_container_width=True
    )

    pais_principal = paises.iloc[0]

    st.write(
        f"Como podemos observar, {pais_principal['Pais']} es el pais "
        f"que registra mas reservas, con {int(pais_principal['Reservas']):,}. "
        f"O sea, es el pais con mayor cantidad de reservas dentro de estos datos."
    )

    # Noches
    st.subheader('¿Cuantas noches se quedan los clientes?')

    figura_noches = px.histogram(
        reservas,
        x='noches',
        nbins=14,
        title='Distribucion de noches por reserva',
        labels={
            'noches': 'Cantidad de noches',
            'count': 'Cantidad de reservas'
        }
    )

    figura_noches = estilo_grafico(figura_noches)

    st.plotly_chart(
        figura_noches,
        use_container_width=True
    )

    promedio_noches = reservas['noches'].mean()

    promedio_reserva = reservas['monto_reserva_origen'].mean()

    col1, col2 = st.columns(2)

    col1.metric(
        'Promedio de noches',
        f'{promedio_noches:.2f}'
    )

    col2.metric(
        'Importe promedio de reserva',
        f'{promedio_reserva:,.2f}'
    )

    st.caption(
        'El importe se muestra en la moneda original de cada registro.'
    )

    # Relacion entre noches e importe
    st.subheader('¿Quedarse mas noches significa gastar mas?')

    figura_relacion = px.scatter(
        reservas,
        x='noches',
        y='monto_reserva_origen',
        title='Relacion entre noches e importe de reserva',
        labels={
            'noches': 'Cantidad de noches',
            'monto_reserva_origen': 'Importe de reserva'
        },
        opacity=0.55
    )

    figura_relacion = estilo_grafico(figura_relacion)

    st.plotly_chart(
        figura_relacion,
        use_container_width=True
    )

    correlacion = reservas[
        ['noches', 'monto_reserva_origen']
    ].corr().iloc[0, 1]

    st.write(
        f"La correlacion entre las noches y el importe de reserva es {correlacion:.2f}. "
        f"Esto nos ayuda a ver que tan relacionadas estan ambas variables. "
        f"Ojo, esto no significa que estemos midiendo todo lo que gasta el cliente "
        f"dentro del hotel, sino solamente el importe registrado en la reserva."
    )


# --------------------------------------------------
# SECCION 4: CAMBIO DE MONEDA
# --------------------------------------------------

elif seccion == 'Cambio de moneda':

    st.header('Cambio de moneda')

    # Indicadores
    total_cambios = cambios['id_cambio'].count()

    tipos_turista = cambios['tipo_turista'].nunique()

    cantidad_monedas = cambios['CurrencyKey'].nunique()

    anio_inicio = int(cambios['CalendarYear'].min())

    anio_fin = int(cambios['CalendarYear'].max())

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        'Operaciones registradas',
        f'{total_cambios:,}'
    )

    col2.metric(
        'Tipos de turista',
        f'{tipos_turista}'
    )

    col3.metric(
        'Monedas utilizadas',
        f'{cantidad_monedas}'
    )

    col4.metric(
        'Periodo',
        f'{anio_inicio} - {anio_fin}'
    )

    # Tipo de turista
    st.subheader('¿Que tipo de turista realiza mas operaciones?')

    turistas = cambios.groupby(
        'tipo_turista'
    )['id_cambio'].count().reset_index()

    turistas.columns = ['Tipo de turista', 'Operaciones']

    turistas = turistas.sort_values(
        'Operaciones',
        ascending=False
    )

    figura_turistas = px.bar(
        turistas,
        x='Tipo de turista',
        y='Operaciones',
        title='Operaciones por tipo de turista',
        text='Operaciones'
    )

    figura_turistas = estilo_grafico(figura_turistas)

    st.plotly_chart(
        figura_turistas,
        use_container_width=True
    )

    turista_principal = turistas.iloc[0]

    st.write(
        f"El grupo que realiza mas operaciones es "
        f"{turista_principal['Tipo de turista']}, con "
        f"{int(turista_principal['Operaciones']):,} operaciones. "
        f"O sea, es el grupo que aparece con mayor frecuencia en estos registros."
    )

    st.dataframe(
        turistas,
        use_container_width=True,
        hide_index=True
    )

    # Evolucion anual
    st.subheader('¿Como cambian las operaciones con los años?')

    por_anio = cambios.groupby(
        'CalendarYear'
    )['id_cambio'].count().reset_index()

    por_anio.columns = ['Anio', 'Operaciones']

    figura_anual = px.line(
        por_anio,
        x='Anio',
        y='Operaciones',
        markers=True,
        title='Operaciones de cambio por año'
    )

    figura_anual = estilo_grafico(figura_anual)

    st.plotly_chart(
        figura_anual,
        use_container_width=True
    )

    anio_mayor = por_anio.sort_values(
        'Operaciones',
        ascending=False
    ).iloc[0]

    st.write(
        f"Como podemos ver, el año con mas operaciones fue "
        f"{int(anio_mayor['Anio'])}, con "
        f"{int(anio_mayor['Operaciones']):,} registros."
    )

    # Monedas
    st.subheader('¿Que monedas aparecen mas veces?')

    por_moneda = cambios.groupby(
        ['CurrencyAlternateKey', 'CurrencyName']
    )['id_cambio'].count().reset_index()

    por_moneda.columns = [
        'Codigo',
        'Moneda',
        'Operaciones'
    ]

    por_moneda = por_moneda.sort_values(
        'Operaciones',
        ascending=False
    ).head(10)

    por_moneda['Nombre de moneda'] = (
        por_moneda['Codigo'] + ' - ' + por_moneda['Moneda']
    )

    figura_monedas = px.bar(
        por_moneda,
        x='Nombre de moneda',
        y='Operaciones',
        title='Diez monedas con mas operaciones',
        text='Operaciones'
    )

    figura_monedas = estilo_grafico(figura_monedas)

    st.plotly_chart(
        figura_monedas,
        use_container_width=True
    )

    st.dataframe(
        por_moneda[['Codigo', 'Moneda', 'Operaciones']],
        use_container_width=True,
        hide_index=True
    )

    st.info(
        'Los importes se mantienen en su moneda de origen. No se suman monedas diferentes '
        'como si fueran una sola, porque primero tendriamos que confirmar como se aplica '
        'la tasa de cambio.'
    )

