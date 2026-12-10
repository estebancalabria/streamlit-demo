from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title='Dashboard ejecutivo | Operaciones bancarias',page_icon='🏦',layout='wide')
DATA=Path(__file__).parent/'OB-OperacionesBancarias.xlsx'
@st.cache_data
def load():
    df=pd.read_excel(DATA,sheet_name='Hoja1',engine='openpyxl')
    needed={'Sucursal','Producto','Monto','Estado'}
    if not needed.issubset(df.columns):
        st.error('Faltan columnas necesarias en el Excel.')
        st.stop()
    return df

df=load()
fmt=lambda n:f'${n:,.2f}'
st.title('🏦 Dashboard ejecutivo | Operaciones bancarias')
st.caption('Datos reales del Excel • Todos los estados incluidos salvo indicación contraria • Montos registrados, no ingresos ni rentabilidad')

with st.sidebar:
    st.header('Exploración')
    suc=st.multiselect('Sucursal',sorted(df['Sucursal'].dropna().unique()),default=[])
    prod=st.multiselect('Producto',sorted(df['Producto'].dropna().unique()),default=[])
    estado=st.multiselect('Estado',sorted(df['Estado'].dropna().unique()),default=[])
    st.info('Los filtros afectan las tarjetas y los gráficos de barras y pie. El histograma y el mapa de calor conservan sus universos originales para reproducir los análisis de clase.')

filtered=df.copy()
for field,choices in [('Sucursal',suc),('Producto',prod),('Estado',estado)]:
    if choices: filtered=filtered[filtered[field].isin(choices)]

m1,m2,m3,m4=st.columns(4)
m1.metric('Operaciones',f'{len(filtered):,}')
m2.metric('Monto registrado',fmt(filtered['Monto'].sum()))
m3.metric('Completadas',f"{100*(filtered['Estado']=='Completada').mean():.1f}%" if len(filtered) else 'N/D')
m4.metric('Rechazadas',f"{100*(filtered['Estado']=='Rechazada').mean():.1f}%" if len(filtered) else 'N/D')

money_axis=FuncFormatter(lambda x,pos:f'${x/1e6:.0f} M')

st.subheader('1. Monto acumulado por producto')
if not filtered.empty:
    grouped=filtered.groupby('Producto')['Monto'].sum().sort_values(ascending=False)
    fig,ax=plt.subplots(figsize=(11,5.2))
    ax.barh(grouped.index,grouped.values,color='#147F93')
    ax.invert_yaxis()
    ax.set_xlim(0,max(grouped.max()*1.24,1))
    ax.xaxis.set_major_formatter(money_axis)
    ax.set_xlabel('Monto acumulado ($)')
    for i,value in enumerate(grouped.values):
        ax.text(value+grouped.max()*.012,i,fmt(value),va='center',fontsize=9)
    ax.spines[['top','right']].set_visible(False)
    fig.tight_layout()
    st.pyplot(fig,use_container_width=True)
    plt.close(fig)
else: st.warning('No hay operaciones con estos filtros.')

st.subheader('2. Participación monetaria por producto | Top 5 + Otros')
if not filtered.empty:
    top=grouped.head(5)
    values=pd.concat([top,pd.Series({'Otros':grouped.iloc[5:].sum()})]) if len(grouped)>5 else top
    fig,ax=plt.subplots(figsize=(12,5.8))
    wedges,_,_=ax.pie(values.values,startangle=90,autopct=lambda p:f'{p:.1f}%' if p>=3 else '',pctdistance=.73,
                         colors=['#126782','#27A3A1','#76B5C5','#E4A347','#6A81B5','#B5BEC9'][:len(values)],
                         wedgeprops={'edgecolor':'white','linewidth':1.5})
    ax.legend(wedges,[f'{n} | {fmt(v)}' for n,v in values.items()],title='Producto | Monto',loc='center left',bbox_to_anchor=(1.02,.5),frameon=False,fontsize=9)
    fig.subplots_adjust(left=.02,right=.67,top=.97,bottom=.05)
    st.pyplot(fig,use_container_width=True)
    plt.close(fig)
else: st.info('Sin datos para el gráfico de pie.')

st.subheader('3. Distribución de montos de préstamos')
st.caption('Préstamo Hipotecario + Préstamo Personal. Sin filtros, para preservar el histograma original.')
loans=df[df['Producto'].isin(['Préstamo Hipotecario','Préstamo Personal'])]['Monto'].dropna()
fig,ax=plt.subplots(figsize=(11,5))
ax.hist(loans,bins=24,color='#3A93A8',edgecolor='white')
ax.axvline(loans.mean(),color='#C13F3B',linestyle='--',linewidth=2.5,label=f'Media: {fmt(loans.mean())}')
ax.axvline(loans.median(),color='#1E3858',linewidth=2.5,label=f'Mediana: {fmt(loans.median())}')
ax.set_xlabel('Monto por registro ($)');ax.set_ylabel('Cantidad de registros')
ax.xaxis.set_major_formatter(FuncFormatter(lambda x,p:f'${x:,.0f}'))
ax.legend();fig.tight_layout();st.pyplot(fig,use_container_width=True);plt.close(fig)

st.subheader('4. Estados por sucursal | Top 5 por monto registrado')
st.caption('Porcentaje respecto de TODAS las operaciones de cada sucursal; no solo los tres estados mostrados. Sin filtros para mantener el Top 5 original.')
top_branches=df.groupby('Sucursal')['Monto'].sum().nlargest(5).index.tolist()
states=['Rechazada','Cancelada','Completada']
counts=pd.crosstab(df['Sucursal'],df['Estado']).reindex(index=top_branches,columns=states,fill_value=0)
percent=counts.div(df.groupby('Sucursal').size().reindex(top_branches),axis=0)*100
fig,ax=plt.subplots(figsize=(10,5))
im=ax.imshow(percent.values,cmap='YlGnBu',vmin=0,vmax=100,aspect='auto')
ax.set_xticks(range(3),['Rechazadas','Canceladas','Completadas'])
ax.set_yticks(range(5),top_branches)
for i in range(5):
    for j in range(3):
        v=percent.iloc[i,j]
        ax.text(j,i,f'{v:.1f}%',ha='center',va='center',weight='bold',color='white' if v>48 else '#183044',fontsize=12)
fig.colorbar(im,ax=ax,label='% del total de la sucursal',shrink=.85)
fig.tight_layout();st.pyplot(fig,use_container_width=True);plt.close(fig)

st.divider()
st.markdown('**Lectura ejecutiva:** El mayor monto registrado corresponde a Préstamo Hipotecario. Los importes de todos los estados están incluidos, por lo que no equivalen a ingresos del banco. No hay fechas en el archivo para construir tendencias temporales.')
st.caption('Fuente: OB-OperacionesBancarias.xlsx, hoja Hoja1. Archivo utilizado únicamente para lectura.')
