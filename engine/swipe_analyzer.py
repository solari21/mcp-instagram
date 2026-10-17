"""
swipe_analyzer.py - Analizador de Reels virales y generación de Swipe File por múltiplo outlier.
Calcula la mediana de la cuenta, el factor multiplicador (views / mediana) y clasifica la fórmula de gancho empleada.
"""

import statistics
from typing import Dict, Any, List, Optional
from .hook_scorer import classify_hook, evaluate_hook


def analyze_reels_swipe(reels_data: List[Dict[str, Any]], account_median: Optional[float] = None) -> Dict[str, Any]:
    """
    Analiza una lista de reels:
    reels_data: lista de dicts con:
      - 'views': int (obligatorio)
      - 'hook': str (obligatorio)
      - 'account': str (opcional)
      - 'url': str (opcional)
      - 'likes': int (opcional)
      - 'comments': int (opcional)
    """
    if not reels_data:
        return {"error": "Lista de reels vacía para análisis."}

    # Extraer visualizaciones válidas
    views_list = [r.get("views", 0) for r in reels_data if isinstance(r.get("views"), (int, float)) and r.get("views", 0) > 0]
    
    if not views_list:
        return {"error": "No se encontraron cifras de visualizaciones válidas en los reels proporcionados."}

    # Calcular o usar mediana base
    if account_median and account_median > 0:
        base_median = float(account_median)
        median_source = "Proporcionada por el usuario"
    else:
        base_median = float(statistics.median(views_list))
        median_source = "Calculada automáticamente a partir del conjunto"

    processed: List[Dict[str, Any]] = []
    for r in reels_data:
        views = float(r.get("views", 0))
        hook = str(r.get("hook", "")).strip()
        account = str(r.get("account", "@cuenta")).strip()
        
        # Múltiplo outlier: cuántas veces supera a la mediana
        multiple = round(views / base_median, 2) if base_median > 0 else 1.0
        
        # Clasificar y puntuar el gancho
        classified = classify_hook(hook) if hook else None
        hook_eval = evaluate_hook(hook) if hook else None
        
        processed.append({
            "account": account,
            "views": int(views),
            "multiplo_outlier": multiple,
            "es_outlier_real": multiple >= 2.5,
            "hook": hook,
            "formula_gancho": classified["name"] if classified else "No clasificada",
            "id_formula": classified["id"] if classified else None,
            "nota_gancho": hook_eval["nota_final"] if hook_eval else 0.0,
            "url": r.get("url", "")
        })

    # Ordenar por múltiplo de mayor a menor
    ranked = sorted(processed, key=lambda x: x["multiplo_outlier"], reverse=True)
    
    # Análisis de terciles (Top 33% vs Bottom 33%)
    n = len(ranked)
    top_third = ranked[:max(1, n // 3)]
    bottom_third = ranked[-max(1, n // 3):]
    
    top_formulas = [item["formula_gancho"] for item in top_third if item["formula_gancho"] != "No clasificada"]
    
    avg_top_multiple = round(statistics.mean([item["multiplo_outlier"] for item in top_third]), 2)
    avg_top_score = round(statistics.mean([item["nota_gancho"] for item in top_third]), 1)
    
    insights = []
    if top_formulas:
        insights.append(f"Las fórmulas dominantes en el Top fueron: {', '.join(set(top_formulas))}.")
    insights.append(f"El tercio superior superó a la mediana en un promedio de {avg_top_multiple}x (nota media de gancho: {avg_top_score}/100).")
    
    # Formatear salida tipo Swipe File
    swipe_lines = [
        f"SWIPE FILE  ·  {len(ranked)} reels analizados  ·  Mediana base: {int(base_median):,} ({median_source})",
        "=" * 74
    ]
    for r in ranked:
        tag = f"#{r['id_formula']}" if r['id_formula'] else "-"
        outlier_badge = "🔥 HIT" if r['es_outlier_real'] else "  NORMAL"
        swipe_lines.append(
            f"  {r['multiplo_outlier']:>5.1f}x  {outlier_badge}  {r['views']:>10,} views  {tag:>3} {r['formula_gancho']:<22} {r['account']}"
        )
        if r['hook']:
            swipe_lines.append(f"         \"{r['hook'][:65]}\"")
            
    swipe_lines.append("-" * 74)
    swipe_lines.append("CONCLUSIÓN ESTRATÉGICA:")
    for ins in insights:
        swipe_lines.append(f"  • {ins}")

    return {
        "mediana_base": base_median,
        "fuente_mediana": median_source,
        "total_analizados": len(ranked),
        "reels_ordenados": ranked,
        "formulas_ganadoras": list(set(top_formulas)),
        "resumen_swipe_file": "\n".join(swipe_lines)
    }
