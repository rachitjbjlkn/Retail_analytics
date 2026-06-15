import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Sum, F, FloatField, ExpressionWrapper
from core.models import Transaction

COLORS = ['#6C63FF','#FF6584','#43B89C','#F7C59F','#A8DADC','#E63946','#F4A261','#2A9D8F','#E9C46A','#264653']

def fig_to_html(fig):
    return fig.to_html(full_html=False, include_plotlyjs=False)

def get_df():
    qs = Transaction.objects.annotate(
        total_value=ExpressionWrapper(
            F('number_of_items_purchased') * F('cost_per_item'),
            output_field=FloatField()
        )
    ).values('transaction_id','transaction_time','item_code','item_description',
             'number_of_items_purchased','cost_per_item','country','total_value')
    return pd.DataFrame(list(qs))

def dashboard(request):
    df = get_df()
    df['transaction_time'] = pd.to_datetime(df['transaction_time'])
    total_revenue = df['total_value'].sum()
    total_txns    = len(df)
    avg_order     = df['total_value'].mean()
    top_item      = df.groupby('item_description')['total_value'].sum().idxmax()

    df['month'] = df['transaction_time'].dt.to_period('M').dt.to_timestamp()
    monthly = df.groupby('month')['total_value'].sum().reset_index()

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly['month'], y=monthly['total_value'],
        mode='lines+markers', line=dict(color=COLORS[0], width=2.5),
        marker=dict(size=6), fill='tozeroy', fillcolor='rgba(108,99,255,0.2)',
        name='Revenue'
    ))
    fig.update_layout(
        title=dict(text='Monthly Revenue Trend', font=dict(size=16)),
        xaxis=dict(title=''), yaxis=dict(title='', tickprefix='$'),
        template='plotly_white', margin=dict(l=40,r=20,t=50,b=40),
        height=320, paper_bgcolor='white', plot_bgcolor='white',
        hovermode='x unified'
    )
    fig.update_xaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    fig.update_yaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    trend_chart = fig_to_html(fig)

    country_rev = df.groupby('country')['total_value'].sum().nlargest(6)
    fig2 = go.Figure()
    fig2.add_trace(go.Pie(
        labels=country_rev.index, values=country_rev.values,
        marker=dict(colors=COLORS, line=dict(color='white', width=2)),
        textfont=dict(size=12, color='white'),
        textinfo='label+percent', textposition='inside',
        hovertemplate='%{label}<br>$%{value:,.2f}<extra></extra>'
    ))
    fig2.update_layout(
        title=dict(text='Revenue by Country', font=dict(size=16)),
        template='plotly_white', margin=dict(l=20,r=20,t=50,b=20),
        height=370, paper_bgcolor='white',
        showlegend=False
    )
    country_chart = fig_to_html(fig2)

    top5 = df.groupby('item_description')['total_value'].sum().nlargest(5).sort_values()
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(
        x=top5.values, y=top5.index, orientation='h',
        marker_color=COLORS[:5], marker=dict(line=dict(color='rgba(0,0,0,0.15)', width=1)),
        hovertemplate='$%{x:,.2f}<extra></extra>'
    ))
    fig3.update_layout(
        title=dict(text='Top 5 Products', font=dict(size=14)),
        xaxis=dict(title='', tickprefix='$'), yaxis=dict(title=''),
        template='plotly_white', margin=dict(l=40,r=20,t=40,b=20),
        height=250, paper_bgcolor='white', plot_bgcolor='white',
    )
    fig3.update_xaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    fig3.update_yaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    top5_chart = fig_to_html(fig3)

    ctx = dict(
        total_revenue=f"${total_revenue:,.2f}",
        total_txns=f"{total_txns:,}",
        avg_order=f"${avg_order:,.2f}",
        top_item=top_item,
        trend_chart=trend_chart,
        country_chart=country_chart,
        top5_chart=top5_chart,
    )
    return render(request, 'core/dashboard.html', ctx)

def phase1_data(request):
    df = get_df()
    df['transaction_time'] = pd.to_datetime(df['transaction_time'])
    total = len(df)
    countries = df['country'].unique()
    items = df['item_description'].unique()
    date_min = df['transaction_time'].min().strftime('%d %b %Y')
    date_max = df['transaction_time'].max().strftime('%d %b %Y')
    recent = Transaction.objects.order_by('-transaction_time')[:20]

    country_txns = df.groupby('country')['transaction_id'].count().sort_values()
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=country_txns.values, y=country_txns.index, orientation='h',
        marker_color=COLORS[:len(country_txns)],
        marker=dict(line=dict(color='rgba(0,0,0,0.15)', width=1)),
        hovertemplate='%{x} transactions<extra></extra>'
    ))
    fig.update_layout(
        title=dict(text='Transactions by Country', font=dict(size=16)),
        xaxis=dict(title=''), yaxis=dict(title=''),
        template='plotly_white', margin=dict(l=40,r=20,t=50,b=40),
        height=380, paper_bgcolor='white', plot_bgcolor='white',
    )
    fig.update_xaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    fig.update_yaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    country_chart = fig_to_html(fig)

    ctx = dict(
        total=total, countries=countries, items=items,
        date_min=date_min, date_max=date_max, recent=recent,
        country_chart=country_chart,
    )
    return render(request, 'core/phase1.html', ctx)

def phase2_cleaning(request):
    df = get_df()
    df['transaction_time'] = pd.to_datetime(df['transaction_time'])
    q1 = df['cost_per_item'].quantile(0.25)
    q3 = df['cost_per_item'].quantile(0.75)
    iqr = q3 - q1
    low, high = q1 - 1.5*iqr, q3 + 1.5*iqr
    outliers = df[(df['cost_per_item'] < low) | (df['cost_per_item'] > high)]
    nulls = df.isnull().sum().to_dict()
    total_nulls = sum(nulls.values())

    fig1 = go.Figure()
    fig1.add_trace(go.Box(
        x=df['cost_per_item'], orientation='h', name='Cost Per Item',
        boxmean='sd', marker_color=COLORS[0], line=dict(color='#333'),
        fillcolor=COLORS[0], whiskerwidth=0.6
    ))
    fig1.update_layout(
        title=dict(text='Cost Per Item — Outlier Detection (IQR)', font=dict(size=16)),
        xaxis=dict(title='Cost ($)'), yaxis=dict(showticklabels=False),
        template='plotly_white', margin=dict(l=40,r=20,t=50,b=40),
        height=280, paper_bgcolor='white', plot_bgcolor='white',
    )
    fig1.update_xaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    fig1.update_yaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    box_chart = fig_to_html(fig1)

    fig2 = go.Figure()
    fig2.add_trace(go.Histogram(
        x=df['cost_per_item'], nbinsx=30,
        marker_color=COLORS[0], marker=dict(line=dict(color='white', width=1)),
        hovertemplate='Cost: $%{x:.2f}<br>Count: %{y}<extra></extra>'
    ))
    fig2.update_layout(
        title=dict(text='Cost Per Item Distribution', font=dict(size=16)),
        xaxis=dict(title='Cost ($)'), yaxis=dict(title='Frequency'),
        template='plotly_white', margin=dict(l=40,r=20,t=50,b=40),
        height=280, paper_bgcolor='white', plot_bgcolor='white',
        bargap=0.05
    )
    fig2.update_xaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    fig2.update_yaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    hist_chart = fig_to_html(fig2)

    df['total_sales_value'] = df['number_of_items_purchased'] * df['cost_per_item']
    df['month'] = df['transaction_time'].dt.strftime('%Y-%m')
    preview = df[['transaction_id','item_description','number_of_items_purchased',
                   'cost_per_item','total_sales_value','month','country']].head(10).to_dict('records')

    stats = dict(
        rows=len(df), nulls=total_nulls,
        outlier_count=len(outliers),
        low_bound=round(low,2), high_bound=round(high,2),
    )
    ctx = dict(stats=stats, box_chart=box_chart, hist_chart=hist_chart, preview=preview)
    return render(request, 'core/phase2.html', ctx)

def phase3_analysis(request):
    df = get_df()
    df['transaction_time'] = pd.to_datetime(df['transaction_time'])
    df['month'] = df['transaction_time'].dt.to_period('M').dt.to_timestamp()
    df['hour']  = df['transaction_time'].dt.hour

    top_prod = df.groupby('item_description')['total_value'].sum().nlargest(10).sort_values()
    fig1 = go.Figure()
    fig1.add_trace(go.Bar(
        x=top_prod.values, y=top_prod.index, orientation='h',
        marker_color=COLORS[:len(top_prod)],
        marker=dict(line=dict(color='rgba(0,0,0,0.15)', width=1)),
        hovertemplate='$%{x:,.2f}<extra></extra>'
    ))
    fig1.update_layout(
        title=dict(text='Top Products by Revenue', font=dict(size=16)),
        xaxis=dict(title='', tickprefix='$'), yaxis=dict(title=''),
        template='plotly_white', margin=dict(l=40,r=20,t=50,b=40),
        height=380, paper_bgcolor='white', plot_bgcolor='white',
    )
    fig1.update_xaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    fig1.update_yaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    chart1 = fig_to_html(fig1)

    top4 = df.groupby('country')['total_value'].sum().nlargest(4).index
    fig2 = go.Figure()
    for i, c in enumerate(top4):
        sub = df[df['country']==c].groupby('month')['total_value'].sum()
        fig2.add_trace(go.Scatter(
            x=sub.index, y=sub.values, mode='lines+markers',
            name=c, line=dict(color=COLORS[i], width=2), marker=dict(size=5)
        ))
    fig2.update_layout(
        title=dict(text='Monthly Revenue by Country (Top 4)', font=dict(size=16)),
        xaxis=dict(title=''), yaxis=dict(title='', tickprefix='$'),
        template='plotly_white', margin=dict(l=40,r=20,t=50,b=40),
        height=370, paper_bgcolor='white', plot_bgcolor='white',
        legend=dict(bgcolor='rgba(255,255,255,0.8)'),
        hovermode='x unified'
    )
    fig2.update_xaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    fig2.update_yaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    chart2 = fig_to_html(fig2)

    top5_items = df.groupby('item_description')['total_value'].sum().nlargest(5).index
    heat = df[df['item_description'].isin(top5_items)].pivot_table(
        index='item_description', columns='hour', values='total_value', aggfunc='sum', fill_value=0)
    fig3 = go.Figure()
    fig3.add_trace(go.Heatmap(
        z=heat.values, x=heat.columns, y=heat.index,
        colorscale='viridis',
        hovertemplate='Item: %{y}<br>Hour: %{x}<br>Revenue: $%{z:,.2f}<extra></extra>'
    ))
    fig3.update_layout(
        title=dict(text='Sales Heatmap: Top Items x Hour of Day', font=dict(size=16)),
        xaxis=dict(title='Hour'), yaxis=dict(title=''),
        template='plotly_white', margin=dict(l=60,r=20,t=50,b=40),
        height=320, paper_bgcolor='white', plot_bgcolor='white',
    )
    chart3 = fig_to_html(fig3)

    hourly_txns = df.groupby('hour')['transaction_id'].count().reset_index()
    fig4 = go.Figure()
    fig4.add_trace(go.Bar(
        x=hourly_txns['hour'], y=hourly_txns['transaction_id'],
        marker_color=COLORS[0], marker=dict(line=dict(color='rgba(0,0,0,0.15)', width=1)),
        hovertemplate='Hour: %{x}:00<br>Transactions: %{y}<extra></extra>'
    ))
    fig4.update_layout(
        title=dict(text='Transactions by Hour of Day', font=dict(size=16)),
        xaxis=dict(title='Hour', dtick=2), yaxis=dict(title='Transaction Count'),
        template='plotly_white', margin=dict(l=40,r=20,t=50,b=40),
        height=320, paper_bgcolor='white', plot_bgcolor='white',
        bargap=0.1
    )
    fig4.update_xaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    fig4.update_yaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    chart4 = fig_to_html(fig4)

    ctx = dict(chart1=chart1, chart2=chart2, chart3=chart3, chart4=chart4)
    return render(request, 'core/phase3.html', ctx)

def phase4_report(request):
    df = get_df()
    df['transaction_time'] = pd.to_datetime(df['transaction_time'])

    product_report = df.groupby('item_description').agg(
        transactions=('transaction_id','count'),
        total_qty=('number_of_items_purchased','sum'),
        total_revenue=('total_value','sum'),
        avg_revenue=('total_value','mean'),
        avg_cost=('cost_per_item','mean'),
    ).reset_index().sort_values('total_revenue', ascending=False).round(2)

    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(
        x=product_report['avg_cost'], y=product_report['total_revenue'],
        mode='markers+text', text=product_report['item_description'],
        textposition='top center', textfont=dict(size=9),
        marker=dict(color=COLORS[0], size=product_report['transactions']*2, sizeref=2./max(product_report['transactions']), sizemin=8, line=dict(color='white', width=1)),
        hovertemplate='%{text}<br>Avg Cost: $%{x:.2f}<br>Revenue: $%{y:,.2f}<br>Transactions: %{marker.size}<extra></extra>'
    ))
    fig1.update_layout(
        title=dict(text='Product Profitability: Avg Cost vs Total Revenue', font=dict(size=16)),
        xaxis=dict(title='Avg Cost ($)'), yaxis=dict(title='Total Revenue ($)', tickprefix='$'),
        template='plotly_white', margin=dict(l=40,r=20,t=50,b=40),
        height=450, paper_bgcolor='white', plot_bgcolor='white',
        hovermode='closest'
    )
    fig1.update_xaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    fig1.update_yaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    scatter_chart = fig_to_html(fig1)

    dow = df.copy()
    dow['day_name'] = dow['transaction_time'].dt.day_name()
    day_order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
    day_txns = dow.groupby('day_name')['transaction_id'].count().reindex(day_order).fillna(0)
    fig2 = go.Figure()
    fig2.add_trace(go.Bar(
        x=day_txns.index, y=day_txns.values,
        marker_color=[COLORS[0], COLORS[1], COLORS[2], COLORS[3], COLORS[4], COLORS[5], COLORS[6]],
        marker=dict(line=dict(color='white', width=1)),
        hovertemplate='%{x}<br>Transactions: %{y}<extra></extra>'
    ))
    fig2.update_layout(
        title=dict(text='Transactions by Day of Week', font=dict(size=16)),
        xaxis=dict(title=''), yaxis=dict(title='Transaction Count'),
        template='plotly_white', margin=dict(l=40,r=20,t=50,b=40),
        height=350, paper_bgcolor='white', plot_bgcolor='white',
        bargap=0.2
    )
    fig2.update_xaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    fig2.update_yaxes(gridcolor='#d0d0dd', zerolinecolor='#ccc')
    dow_chart = fig_to_html(fig2)

    country_summary = df.groupby('country').agg(
        transactions=('transaction_id','count'),
        total_revenue=('total_value','sum'),
        avg_order=('total_value','mean'),
    ).reset_index().sort_values('total_revenue', ascending=False).round(2)

    ctx = dict(
        product_report=product_report.to_dict('records'),
        country_summary=country_summary.to_dict('records'),
        scatter_chart=scatter_chart,
        dow_chart=dow_chart,
    )
    return render(request, 'core/phase4.html', ctx)

def api_filter(request):
    country = request.GET.get('country', '')
    item    = request.GET.get('item', '')
    qs = Transaction.objects.all()
    if country: qs = qs.filter(country=country)
    if item:    qs = qs.filter(item_description__icontains=item)
    qs = qs.annotate(total_value=ExpressionWrapper(
        F('number_of_items_purchased') * F('cost_per_item'), output_field=FloatField()
    ))
    total = qs.aggregate(t=Sum('total_value'))['t'] or 0
    count = qs.count()
    return JsonResponse({'total_revenue': round(total,2), 'count': count})
