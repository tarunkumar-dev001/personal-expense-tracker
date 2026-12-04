import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go


def plot_expense_by_category(df):
    expense_df = df[df["type"] == "Expense"]
    fig, ax = plt.subplots(figsize=(6, 5.2), facecolor="white")
    ax.set_facecolor("white")
    if expense_df.empty:
        ax.text(0.5, 0.5, "No expense data yet", ha="center", va="center", color="#686D7A")
        ax.axis("off")
        return fig

    totals = expense_df.groupby("category")["amount"].sum().sort_values(ascending=False)
    colors = ["#315BCC", "#177E89", "#D27A3D", "#C8A64A", "#7A67A9", "#DA6874", "#4C78A8", "#6F7D86"]
    ax.pie(totals.values, labels=None, autopct="%1.0f%%", pctdistance=0.78, startangle=90,
           colors=colors[:len(totals)], textprops={"color": "#1B1D26", "fontsize": 9, "fontweight": "bold"},
           wedgeprops={"edgecolor": "white", "linewidth": 2, "width": 0.34})
    ax.text(0, 0.05, f"{totals.sum():,.0f}", ha="center", va="center", color="#1B1D26",
            fontsize=15, fontweight="bold")
    ax.text(0, -0.13, "total spent", ha="center", va="center", color="#686D7A", fontsize=8)
    ax.legend(totals.index, loc="lower center", bbox_to_anchor=(0.5, -0.12), ncol=2,
              frameon=False, fontsize=10, labelcolor="#1B1D26")
    ax.set_title("Expenses by Category", color="#1B1D26", fontsize=14, fontweight="bold", pad=14)
    ax.axis("equal")
    fig.tight_layout()
    return fig


def plot_income_vs_expense(df):
    fig, ax = plt.subplots(figsize=(6, 3.8), facecolor="white")
    ax.set_facecolor("white")
    if df.empty:
        ax.text(0.5, 0.5, "No data available", ha="center", va="center")
        ax.axis("off")
        return fig

    income = df.loc[df["type"] == "Income", "amount"].sum()
    expenses = df.loc[df["type"] == "Expense", "amount"].sum()
    bars = ax.bar(["Income", "Expenses"], [income, expenses], width=0.58,
                  color=["#315BCC", "#D27A3D"])
    ax.set_title("Income vs Expenses", color="#1B1D26", fontsize=14, fontweight="bold", pad=14)
    ax.set_ylabel("Amount", color="#686D7A")
    ax.tick_params(colors="#1B1D26", labelsize=10)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#DFE2EA")
    ax.grid(axis="y", color="#ECEEF4", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.bar_label(bars, fmt="%.0f", padding=5, color="#1B1D26", fontweight="bold", fontsize=11)
    fig.tight_layout()
    return fig


def monthly_trend_chart(df):
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False)
        fig.update_layout(height=340, paper_bgcolor="#ffffff", plot_bgcolor="#ffffff")
        return fig

    monthly = df.copy()
    monthly["month"] = monthly["date"].dt.to_period("M").dt.to_timestamp()
    summary = monthly.pivot_table(index="month", columns="type", values="amount", aggfunc="sum", fill_value=0).reset_index()
    summary = summary.sort_values("month")
    fig = go.Figure()
    if "Income" in summary:
        fig.add_trace(go.Bar(name="Income", x=summary["month"], y=summary["Income"], marker_color="#315BCC",
                             hovertemplate="Income<br>%{x}: %{y:,.2f}<extra></extra>"))
    if "Expense" in summary:
        fig.add_trace(go.Bar(name="Expenses", x=summary["month"], y=summary["Expense"], marker_color="#D27A3D",
                             hovertemplate="Expenses<br>%{x}: %{y:,.2f}<extra></extra>"))
    fig.update_layout(
        template="plotly_white",
        barmode="group",
        height=340,
        title=dict(text="Monthly Cash Flow", font=dict(size=18, color="#1B1D26")),
        font=dict(family="Arial, sans-serif", size=12, color="#1B1D26"),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        margin=dict(l=20, r=20, t=45, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                    font=dict(size=13, color="#1B1D26")),
        xaxis=dict(showgrid=False, linecolor="#DFE2EA", tickangle=-25,
                   tickfont=dict(size=13, color="#1B1D26"),
                   title_font=dict(size=12, color="#1B1D26"),
                   tickformat="%b %Y"),
        yaxis=dict(gridcolor="#ECEEF4", zeroline=False, tickformat=",.0f",
                   tickfont=dict(size=13, color="#1B1D26"),
                   title_font=dict(size=12, color="#1B1D26")),
    )
    return fig


def spending_trend_chart(df):
    expenses = df[df["type"] == "Expense"].copy()
    if expenses.empty:
        fig = go.Figure()
        fig.add_annotation(text="No expense data available", showarrow=False)
        fig.update_layout(height=340, paper_bgcolor="#ffffff", plot_bgcolor="#ffffff")
        return fig

    expenses["week"] = expenses["date"].dt.to_period("W-SUN").dt.to_timestamp()
    totals = expenses.groupby("week")["amount"].sum().reset_index()
    totals = totals.sort_values("week")
    fig = go.Figure(go.Scatter(x=totals["week"], y=totals["amount"], mode="lines+markers",
                               line=dict(color="#177E89", width=3),
                               marker=dict(size=7, color="#177E89", line=dict(width=2, color="#FFFFFF")),
                               hovertemplate="Week %{x}<br>Spent: %{y:,.2f}<extra></extra>"))
    fig.update_layout(
        template="plotly_white",
        height=340,
        title=dict(text="Weekly Spending Trend", font=dict(size=18, color="#1B1D26")),
        font=dict(family="Arial, sans-serif", size=12, color="#1B1D26"),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        margin=dict(l=20, r=20, t=45, b=20),
        xaxis=dict(showgrid=False, linecolor="#DFE2EA", tickangle=-35,
                   tickfont=dict(size=13, color="#1B1D26"),
                   tickformat="%d %b"),
        yaxis=dict(gridcolor="#ECEEF4", zeroline=False, tickformat=",.2f",
                   tickfont=dict(size=13, color="#1B1D26")),
    )
    return fig


def budget_chart(budget_rows, df):
    if not budget_rows:
        return go.Figure().add_annotation(text="Set category budgets to see progress", showarrow=False)

    month = budget_rows[0]["month"]
    monthly_expenses = df[(df["type"] == "Expense") & (df["date"].dt.strftime("%Y-%m") == month)]
    spent = monthly_expenses.groupby("category")["amount"].sum().to_dict()
    categories = [row["category"] for row in budget_rows]
    limits = [row["limit_amount"] for row in budget_rows]
    amounts = [spent.get(category, 0) for category in categories]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Spent", x=categories, y=amounts, marker_color="#D27A3D",
                         hovertemplate="%{x}<br>Spent: %{y:,.2f}<extra></extra>"))
    fig.add_trace(go.Bar(name="Budget", x=categories, y=limits, marker_color="#D5DAE5",
                         hovertemplate="%{x}<br>Budget: %{y:,.2f}<extra></extra>"))
    fig.update_layout(
        template="plotly_white",
        barmode="overlay",
        height=340,
        title=dict(text="Category Budget Progress", font=dict(size=18, color="#1B1D26")),
        font=dict(family="Arial, sans-serif", size=13, color="#1B1D26"),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        margin=dict(l=20, r=20, t=45, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(showgrid=False, linecolor="#DFE2EA",
                   tickfont=dict(size=13, color="#1B1D26")),
        yaxis=dict(gridcolor="#ECEEF4", zeroline=False, tickformat=",.0f",
                   tickfont=dict(size=13, color="#1B1D26")),
    )
    return fig
