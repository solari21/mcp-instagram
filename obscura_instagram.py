"""
obscura_instagram.py - Motor de navegación sigilosa y extracción para Instagram con Obscura Stealth.
Proporciona navegación ultraligera (~25 MB RAM), suplantación TLS JA3/JA4, evasión anti-bot,
persistencia de sesión (instagram_storage_state.json) y scraping defensivo de perfiles y reels.
"""

import os
import sys
import json
import time
import subprocess
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Union

CURRENT_DIR = Path(__file__).parent.resolve()
CREDS_FILE = Path(os.environ.get("INSTAGRAM_CREDS_FILE", str(CURRENT_DIR / "credentials.json")))
STORAGE_STATE_FILE = Path(os.environ.get("INSTAGRAM_STORAGE_STATE_FILE", str(CURRENT_DIR / "instagram_storage_state.json")))


def get_credentials() -> Dict[str, str]:
    if not CREDS_FILE.exists():
        return {
            "username": os.environ.get("INSTAGRAM_USER", ""),
            "password": os.environ.get("INSTAGRAM_PASS", "")
        }
    with open(CREDS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


class ObscuraInstagramEngine:
    """Controlador autónomo del motor Obscura Stealth para Instagram."""

    def __init__(self, binary_path: Optional[str] = None):
        user_profile = os.environ.get("USERPROFILE", os.path.expanduser("~"))
        if not binary_path:
            binary_path = os.environ.get(
                "OBSCURA_BIN_PATH",
                os.path.join(user_profile, ".gemini", "config", "bin", "obscura.exe"),
            )
            
        if not os.path.exists(binary_path):
            raise FileNotFoundError(f"Binario de Obscura no encontrado en: {binary_path}")
            
        self.binary_path = binary_path
        self.proc: Optional[subprocess.Popen] = None
        self._msg_id = 0
        self.tools: List[Dict[str, Any]] = []
        self._start_server()
        self._load_saved_session()

    def _start_server(self):
        """Inicia el subproceso Obscura en modo MCP stdio con modo Stealth activo."""
        cmd = [self.binary_path, "--stealth", "mcp"]
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8"
        )
        # Inicializar sesión JSON-RPC
        self._send_rpc("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "obscura-instagram-engine",
                "version": "1.0.0"
            }
        })
        tools_res = self._send_rpc("tools/list", {})
        self.tools = tools_res.get("result", {}).get("tools", [])

    def _send_rpc(self, method: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not self.proc or self.proc.poll() is not None:
            raise RuntimeError("El subproceso de Obscura no está activo.")
            
        self._msg_id += 1
        payload = {
            "jsonrpc": "2.0",
            "id": self._msg_id,
            "method": method
        }
        if params is not None:
            payload["params"] = params
            
        line = json.dumps(payload) + "\n"
        self.proc.stdin.write(line)
        self.proc.stdin.flush()
        
        raw_resp = self.proc.stdout.readline()
        if not raw_resp:
            err = self.proc.stderr.read() if self.proc.stderr else ""
            raise ConnectionError(f"Obscura cerró la conexión stdio. Stderr: {err}")
            
        return json.loads(raw_resp)

    def call_tool(self, name: str, arguments: Optional[Dict[str, Any]] = None) -> Any:
        res = self._send_rpc("tools/call", {
            "name": name,
            "arguments": arguments or {}
        })
        if "error" in res:
            raise RuntimeError(f"Error MCP en {name}: {res['error']}")
            
        result = res.get("result", {})
        content = result.get("content", [])
        if content and isinstance(content, list):
            item = content[0]
            if item.get("type") == "text":
                text = item.get("text", "")
                if text.strip().startswith(("{", "[")):
                    try:
                        return json.loads(text)
                    except Exception:
                        pass
                return text
        return result

    def close(self):
        """Cierra el subproceso de Obscura de forma ordenada."""
        if self.proc and self.proc.poll() is None:
            try:
                self.call_tool("browser_close", {})
            except Exception:
                pass
            self.proc.terminate()
            try:
                self.proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        self.proc = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    # -------------------------------------------------------------
    # Persistencia de Sesión
    # -------------------------------------------------------------

    def _load_saved_session(self) -> bool:
        """Carga el estado de almacenamiento guardado en Obscura si existe."""
        if not STORAGE_STATE_FILE.exists():
            return False
        try:
            with open(STORAGE_STATE_FILE, "r", encoding="utf-8") as f:
                state = json.load(f)
            self.call_tool("browser_set_storage_state", {"state": state})
            return True
        except Exception as e:
            sys.stderr.write(f"Aviso: No se pudo restaurar estado de sesión: {e}\n")
            return False

    def save_session(self) -> bool:
        """Guarda las cookies y almacenamiento actuales en disco."""
        try:
            state = self.call_tool("browser_storage_state", {})
            if state and isinstance(state, dict):
                with open(STORAGE_STATE_FILE, "w", encoding="utf-8") as f:
                    json.dump(state, f, indent=2)
                return True
        except Exception as e:
            sys.stderr.write(f"Error al guardar estado de sesión: {e}\n")
        return False

    # -------------------------------------------------------------
    # Comprobación de Sesión y Autenticación
    # -------------------------------------------------------------

    def check_session(self) -> Dict[str, Any]:
        """Comprueba si la sesión activa de Instagram está autenticada."""
        try:
            self.call_tool("browser_navigate", {
                "url": "https://www.instagram.com/",
                "waitUntil": "domcontentloaded"
            })
            time.sleep(1.5)
            
            # Evaluar si estamos logueados buscando el feed o perfil
            eval_res = self.call_tool("browser_evaluate", {
                "expression": """(() => {
                    const href = window.location.href;
                    const isLogin = href.includes('/accounts/login') || href.includes('/accounts/onetap');
                    const hasNav = !!document.querySelector('svg[aria-label="Direct"], svg[aria-label="Mensajes"], svg[aria-label="Inicio"]');
                    const profileLink = document.querySelector('a[href*="/direct/"], a[role="link"][href^="/"]');
                    return {
                        url: href,
                        is_login_page: isLogin,
                        has_logged_nav: hasNav,
                        title: document.title
                    };
                })()"""
            })
            
            is_login = eval_res.get("is_login_page", True) if isinstance(eval_res, dict) else True
            has_nav = eval_res.get("has_logged_nav", False) if isinstance(eval_res, dict) else False
            logged_in = (not is_login) and (has_nav or "Instagram" in str(eval_res))
            
            creds = get_credentials()
            user = creds.get("username", "")
            
            return {
                "autenticado": logged_in,
                "usuario": user,
                "url_actual": eval_res.get("url") if isinstance(eval_res, dict) else "",
                "archivo_sesion": str(STORAGE_STATE_FILE) if STORAGE_STATE_FILE.exists() else None
            }
        except Exception as e:
            return {
                "autenticado": False,
                "error": str(e)
            }

    def login(self, username: Optional[str] = None, password: Optional[str] = None) -> Dict[str, Any]:
        """Inicia sesión en Instagram mediante formulario web desatendido."""
        creds = get_credentials()
        user = username or creds.get("username", "")
        pwd = password or creds.get("password", "")
        
        if not user or not pwd:
            return {"exito": False, "error": "Credenciales de Instagram no configuradas en credentials.json"}

        try:
            self.call_tool("browser_navigate", {
                "url": "https://www.instagram.com/accounts/login/",
                "waitUntil": "load"
            })
            time.sleep(2.0)
            
            # 1. Aceptar cookies si aparece banner
            self.call_tool("browser_evaluate", {
                "expression": """(() => {
                    const buttons = Array.from(document.querySelectorAll('button'));
                    const acceptBtn = buttons.find(b => {
                        const t = b.textContent.toLowerCase();
                        return t.includes('permitir') || t.includes('allow all') || t.includes('aceptar') || t.includes('decline optional');
                    });
                    if (acceptBtn) {
                        acceptBtn.click();
                        return true;
                    }
                    return false;
                })()"""
            })
            time.sleep(1.0)
            
            # 2. Rellenar usuario y contraseña
            fill_res = self.call_tool("browser_evaluate", {
                "expression": f"""(() => {{
                    const uInput = document.querySelector('input[name="username"]');
                    const pInput = document.querySelector('input[name="password"]');
                    const submitBtn = document.querySelector('button[type="submit"]');
                    
                    if (uInput && pInput) {{
                        uInput.value = {json.dumps(user)};
                        uInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        uInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
                        
                        pInput.value = {json.dumps(pwd)};
                        pInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        pInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
                        
                        setTimeout(() => {{
                            if (submitBtn) submitBtn.click();
                        }}, 500);
                        return {{ filled: true }};
                    }}
                    return {{ filled: false, error: 'Campos de login no encontrados' }};
                }})()"""
            })
            
            time.sleep(4.0)
            
            # 3. Verificar estado post-envío
            check = self.check_session()
            if check.get("autenticado"):
                self.save_session()
                return {
                    "exito": True,
                    "mensaje": f"Sesión iniciada con éxito para @{user}",
                    "estado_guardado": True
                }
            else:
                # Comprobar si pide 2FA o checkpoint
                current_url = check.get("url_actual", "")
                if "challenge" in current_url or "two_factor" in current_url:
                    return {
                        "exito": False,
                        "requiere_2fa": True,
                        "mensaje": "Instagram solicita verificación de seguridad (2FA/SMS/Checkpoint). Usa el lanzador interactivo para completarlo una sola vez.",
                        "url_desafio": current_url
                    }
                return {
                    "exito": False,
                    "mensaje": "No se pudo confirmar el inicio de sesión. Revisa las credenciales o estado de la cuenta.",
                    "url_actual": current_url
                }
        except Exception as e:
            return {"exito": False, "error": str(e)}

    # -------------------------------------------------------------
    # Extracción de Perfil y Reels
    # -------------------------------------------------------------

    def get_profile(self, handle: str) -> Dict[str, Any]:
        """Extrae la información pública de un perfil de Instagram con arquitectura dual (Meta JSON estructurado + fallback DOM)."""
        clean_handle = handle.strip().lstrip("@")
        url = f"https://www.instagram.com/{clean_handle}/"
        
        try:
            self.call_tool("browser_navigate", {
                "url": url,
                "waitUntil": "domcontentloaded"
            })
            time.sleep(2.0)
            
            # Extraer campos mediante script evaluado en V8 con detección de JSON estructurado de Meta
            profile_info = self.call_tool("browser_evaluate", {
                "expression": f"""(() => {{
                    const handle = {json.dumps(clean_handle)};
                    
                    // 1. Intento Prioritario: JSON Estructurado de Meta (SharedData, InitialData o Script Tags)
                    try {{
                        let userObj = null;
                        if (window._sharedData && window._sharedData.entry_data && window._sharedData.entry_data.ProfilePage) {{
                            userObj = window._sharedData.entry_data.ProfilePage[0]?.graphql?.user;
                        }}
                        
                        // Buscar en scripts application/json
                        if (!userObj) {{
                            const scripts = Array.from(document.querySelectorAll('script[type="application/json"]'));
                            for (const s of scripts) {{
                                const content = s.textContent || "";
                                if (content.includes('"biography"') && content.includes('"edge_followed_by"')) {{
                                    try {{
                                        const parsed = JSON.parse(content);
                                        const findUser = (obj) => {{
                                            if (!obj || typeof obj !== 'object') return null;
                                            if (obj.biography !== undefined && obj.edge_followed_by !== undefined) return obj;
                                            for (const k in obj) {{
                                                const res = findUser(obj[k]);
                                                if (res) return res;
                                            }}
                                            return null;
                                        }};
                                        userObj = findUser(parsed);
                                        if (userObj) break;
                                    }} catch (e) {{}}
                                }}
                            }}
                        }}
                        
                        if (userObj) {{
                            return {{
                                handle: handle,
                                nombre: userObj.full_name || handle,
                                biografia: userObj.biography || "",
                                seguidores: userObj.edge_followed_by?.count || 0,
                                seguidos: userObj.edge_follow?.count || 0,
                                total_publicaciones: userObj.edge_owner_to_timeline_media?.count || 0,
                                enlace_externo: userObj.external_url || "",
                                foto_perfil: userObj.profile_pic_url_hd || userObj.profile_pic_url || "",
                                verificado: !!userObj.is_verified,
                                origen_extraccion: "meta_graphql_json_estructurado",
                                url_perfil: window.location.href
                            }};
                        }}
                    }} catch (e) {{}}

                    // 2. Fallback Secundario: Metadatos OpenGraph y Selectores DOM Adaptativos
                    const metaDesc = document.querySelector('meta[property="og:description"]')?.content ||
                                     document.querySelector('meta[name="description"]')?.content || "";
                    const metaTitle = document.querySelector('meta[property="og:title"]')?.content || "";
                    const metaImage = document.querySelector('meta[property="og:image"]')?.content || "";
                    
                    let followers = 0;
                    let following = 0;
                    let posts_count = 0;
                    
                    const mMatch = metaDesc.match(/([\\d,.]+[kKmM]?)\\s+Followers?,\\s+([\\d,.]+[kKmM]?)\\s+Following,\\s+([\\d,.]+[kKmM]?)\\s+Posts/i) ||
                                   metaDesc.match(/([\\d,.]+[kKmM]?)\\s+seguidores?,\\s+([\\d,.]+[kKmM]?)\\s+seguidos?,\\s+([\\d,.]+[kKmM]?)\\s+publicaciones/i);
                    if (mMatch) {{
                        followers = mMatch[1];
                        following = mMatch[2];
                        posts_count = mMatch[3];
                    }}
                    
                    const header = document.querySelector('header');
                    let name = "";
                    let bio = "";
                    let external_link = "";
                    
                    if (header) {{
                        const linkEl = header.querySelector('a[target="_blank"], a[href*="l.instagram.com"]');
                        if (linkEl) external_link = linkEl.textContent || linkEl.href;
                        
                        const bioBlock = Array.from(header.querySelectorAll('div[dir="auto"], span')).find(el => el.textContent.length > 15 && !el.textContent.includes('Follow'));
                        if (bioBlock) bio = bioBlock.innerText;
                    }}
                    
                    if (!name && metaTitle) {{
                        name = metaTitle.split('(@')[0].trim();
                    }}
                    
                    const highlights = Array.from(document.querySelectorAll('ul li, canvas')).map(el => el.closest('li')?.textContent).filter(Boolean);
                    
                    return {{
                        handle: handle,
                        nombre: name || handle,
                        biografia: bio || metaDesc,
                        seguidores: followers,
                        seguidos: following,
                        total_publicaciones: posts_count,
                        enlace_externo: external_link,
                        foto_perfil: metaImage,
                        historias_destacadas: highlights.slice(0, 8),
                        origen_extraccion: "meta_opengraph_dom_fallback",
                        url_perfil: window.location.href
                    }};
                }})()"""
            })
            
            return profile_info if isinstance(profile_info, dict) else {"error": "No se pudo extraer la información del perfil."}
        except Exception as e:
            return {"error": str(e)}

    def get_reels(self, handle: str, limit: int = 12) -> Dict[str, Any]:
        """Extrae los reels recientes de un perfil con sus visualizaciones y enlaces (arquitectura dual JSON/Relay + DOM)."""
        clean_handle = handle.strip().lstrip("@")
        url = f"https://www.instagram.com/{clean_handle}/reels/"
        
        try:
            self.call_tool("browser_navigate", {
                "url": url,
                "waitUntil": "domcontentloaded"
            })
            time.sleep(2.5)
            
            reels_data = self.call_tool("browser_evaluate", {
                "expression": f"""(() => {{
                    const limit = {limit};
                    const clean_handle = {json.dumps(clean_handle)};
                    
                    // 1. Intento Prioritario: Extraer clips desde scripts JSON estructurados de Meta
                    try {{
                        const scripts = Array.from(document.querySelectorAll('script[type="application/json"]'));
                        for (const s of scripts) {{
                            const text = s.textContent || "";
                            if (text.includes('"play_count"') || text.includes('"video_view_count"')) {{
                                try {{
                                    const parsed = JSON.parse(text);
                                    const clipsFound = [];
                                    const findClips = (obj) => {{
                                        if (!obj || typeof obj !== 'object') return;
                                        if (obj.shortcode && (obj.play_count !== undefined || obj.video_view_count !== undefined)) {{
                                            clipsFound.push(obj);
                                            return;
                                        }}
                                        for (const k in obj) {{
                                            findClips(obj[k]);
                                        }}
                                    }};
                                    findClips(parsed);
                                    if (clipsFound.length > 0) {{
                                        return clipsFound.slice(0, limit).map(c => ({{
                                            url: "https://www.instagram.com/reel/" + c.shortcode + "/",
                                            views: c.play_count || c.video_view_count || 0,
                                            views_raw: String(c.play_count || c.video_view_count || "0"),
                                            hook: (c.edge_media_to_caption?.edges?.[0]?.node?.text || c.caption?.text || "Reel de @" + clean_handle).slice(0, 100),
                                            account: "@" + clean_handle,
                                            likes: c.edge_media_preview_like?.count || c.like_count || 0,
                                            comentarios: c.edge_media_to_comment?.count || c.comment_count || 0,
                                            origen_extraccion: "meta_graphql_json_estructurado"
                                        }}));
                                    }}
                                }} catch (e) {{}}
                            }}
                        }}
                    }} catch (e) {{}}

                    // 2. Fallback Secundario: Selectores DOM e iconos de reproducción
                    const links = Array.from(document.querySelectorAll('a[href*="/reel/"]'));
                    const seen = new Set();
                    const results = [];
                    
                    for (const a of links) {{
                        const href = a.href;
                        if (seen.has(href)) continue;
                        seen.add(href);
                        
                        let viewsText = "";
                        const textContent = a.innerText || "";
                        const playEl = a.querySelector('span, svg[aria-label="Reproducir"], svg[aria-label="Play"]');
                        if (playEl) {{
                            const parent = playEl.closest('div');
                            if (parent) viewsText = parent.innerText;
                        }}
                        
                        if (!viewsText) {{
                            const lines = textContent.split('\\n').map(l => l.trim()).filter(Boolean);
                            viewsText = lines[0] || "";
                        }}
                        
                        let viewsNum = 0;
                        const vMatch = viewsText.match(/([\\d,.]+)\\s*([kKmM])?/);
                        if (vMatch) {{
                            let base = parseFloat(vMatch[1].replace(',', '.'));
                            const unit = (vMatch[2] || '').toUpperCase();
                            if (unit === 'K') base *= 1000;
                            else if (unit === 'M') base *= 1000000;
                            viewsNum = Math.round(base);
                        }}
                        
                        const img = a.querySelector('img');
                        const alt = img ? img.alt : "";
                        
                        results.push({{
                            url: href,
                            views: viewsNum,
                            views_raw: viewsText,
                            hook: alt.slice(0, 100) || "Reel de @" + clean_handle,
                            account: "@" + clean_handle,
                            origen_extraccion: "meta_dom_fallback"
                        }});
                        
                        if (results.length >= limit) break;
                    }}
                    return results;
                }})()"""
            })
            
            reels_list = reels_data if isinstance(reels_data, list) else []
            return {
                "cuenta": f"@{clean_handle}",
                "total_reels_extraidos": len(reels_list),
                "reels": reels_list
            }
        except Exception as e:
            return {"error": str(e), "reels": []}
