function lancerSession() {
    const qrContainer = document.getElementById("qrcode");
    const shareZone = document.getElementById("share-zone");

    // 1. Récupération des valeurs du formulaire
    const courseName = document.getElementById('course').value;
    const sessionCode = document.getElementById('code').value;
    const closingTime = document.getElementById('close').value;
    const sessionNum = document.getElementById('num') ? document.getElementById('num').value : "1";

    // Vérification de sécurité de base
    if (!courseName || !sessionCode || !closingTime) {
        alert("Veuillez remplir le nom du cours, le code et l'heure de fermeture.");
        return;
    }

    // 2. Création d'un objet "Léger"
    const data = {
        id: Date.now(),
        c: courseName,
        s: sessionNum,
        k: sessionCode,
        t: closingTime,
        q: [
            { quest: (document.getElementById('q1').value || '').trim(), ans: (document.getElementById('r1').value || '').trim() },
            { quest: (document.getElementById('q2').value || '').trim(), ans: (document.getElementById('r2').value || '').trim() },
            { quest: (document.getElementById('q3') ? document.getElementById('q3').value : '').trim(), ans: (document.getElementById('r3') ? document.getElementById('r3').value : '').trim() }
        ]
    };

    function truncate(str, max) {
        if (!str) return '';
        if (str.length <= max) return str;
        return str.slice(0, Math.max(0, max - 1)) + '…';
    }

    function compressString(s) {
        if (typeof LZString !== 'undefined') return LZString.compressToEncodedURIComponent(s);
        const e = btoa(unescape(encodeURIComponent(s)));
        return e.replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
    }

    // Attempt to detect a LAN IPv4 address using WebRTC STUN candidates.
    // Returns a Promise<string|null> with the first private IPv4 found, or null.
    function getLocalIP(timeoutMs = 1200) {
        return new Promise((resolve) => {
            const ips = new Set();
            try {
                const pc = new RTCPeerConnection({iceServers:[]});
                // create a bogus data channel
                pc.createDataChannel('');
                pc.onicecandidate = (evt) => {
                    if (!evt || !evt.candidate) return;
                    const parts = evt.candidate.candidate.split(' ');
                    for (let i = 0; i < parts.length; i++) {
                        const ipMatch = parts[i].match(/(\d{1,3}(?:\.\d{1,3}){3})/);
                        if (ipMatch) {
                            const ip = ipMatch[1];
                            // private IPv4 ranges
                            if (/^(10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[0-1])\.)/.test(ip)) {
                                ips.add(ip);
                            }
                        }
                    }
                };
                pc.createOffer().then(offer => pc.setLocalDescription(offer)).catch(()=>{});
                // resolve after timeout with first found IP or null
                setTimeout(() => {
                    pc.close();
                    const first = ips.values().next();
                    resolve(first.done ? null : first.value);
                }, timeoutMs);
            } catch (e) {
                resolve(null);
            }
        });
    }

    async function publishSessionToServer(payload) {
        const apiHost = window.location.hostname;
        const candidatePorts = [5000, 5001];
        for (const apiPort of candidatePorts) {
            const apiUrl = window.location.protocol + '//' + apiHost + ':' + apiPort + '/api/session';
            try {
                const resp = await fetch(apiUrl, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)});
                if (!resp.ok) {
                    console.warn('Server responded', resp.status, 'for', apiUrl);
                    continue;
                }
                const j = await resp.json();
                if (j && j.id) return {method: 'sid', value: String(j.id), port: apiPort};
            } catch (e) {
                console.warn('Publish to', apiUrl, 'failed:', e.message || e);
                continue;
            }
        }
        return null;
    }

    // 3. Essayer de réduire automatiquement jusqu'à tenir sous la limite
    const MAX_URL_LEN = 1000;
    const originals = data.q.map(x => ({ quest: x.quest, ans: x.ans }));
    let qLimit = 200, aLimit = 60;
    let attempts = 0;
    let jsonSample = JSON.stringify(data);
    let initialCompressed = compressString(jsonSample);
    let urlInfo = {method:'data', value: 'etudiants.html?data=' + initialCompressed};
    console.log('jsonLen:', jsonSample.length, 'compressedLen:', initialCompressed.length, 'initialUrlLen:', urlInfo.value.length);
    let truncated = false;

    while (urlInfo.value.length > MAX_URL_LEN && attempts < 12) {
        data.q = originals.map(x => ({ quest: truncate(x.quest, qLimit), ans: truncate(x.ans, aLimit) }));
        let j = JSON.stringify(data);
        let comp = compressString(j);
        urlInfo = {method:'data', value: 'etudiants.html?data=' + comp};
        console.log('attempt', attempts, 'qLimit', qLimit, 'aLimit', aLimit, 'compLen', comp.length, 'urlLen', urlInfo.value.length);
        if (urlInfo.value.length <= MAX_URL_LEN) break;
        qLimit = Math.max(8, Math.floor(qLimit * 0.7));
        aLimit = Math.max(3, Math.floor(aLimit * 0.6));
        attempts++;
        truncated = true;
    }

    while (urlInfo.value.length > MAX_URL_LEN && data.q.length > 0) {
        data.q.pop();
        let j2 = JSON.stringify(data);
        let comp2 = compressString(j2);
        urlInfo = {method:'data', value: 'etudiants.html?data=' + comp2};
        console.log('popped question, new compLen', comp2.length, 'urlLen', urlInfo.value.length);
        truncated = true;
    }

    if (urlInfo.value.length > MAX_URL_LEN) {
        alert('Impossible de réduire automatiquement la payload sous la limite du QR. Réduisez manuellement les questions/réponses.');
        return;
    }

    // 4. Publish to server (preferred) and generate QR
    (async function() {
        const serverResult = await publishSessionToServer(data);

        // Build an absolute URL so QR scanners on other devices can open it.
        // If origin is localhost, try to detect a LAN IP and replace it so phones on LAN can access.
        let origin = (window.location && window.location.origin) ? window.location.origin : (window.location.protocol + '//' + window.location.host);
        try {
            const hostIsLocal = /(^localhost$|^127\.|localhost:|127\.)/.test(window.location.hostname + (window.location.port ? ':'+window.location.port : ''));
            if (hostIsLocal) {
                const ip = await getLocalIP(1200);
                if (ip) {
                    const port = window.location.port ? ':' + window.location.port : '';
                    origin = window.location.protocol + '//' + ip + port;
                    console.log('Detected LAN IP, using origin =', origin);
                } else {
                    console.log('LAN IP detection failed; keeping origin =', origin);
                }
            }
        } catch (e) {
            console.warn('Error during local IP detection', e);
        }

        let finalUrl = null;
        if (serverResult && serverResult.method === 'sid') {
            finalUrl = origin + '/' + 'etudiants.html?sid=' + encodeURIComponent(serverResult.value);
            console.log('Published session to server, sid=', serverResult.value);
        } else {
            // urlInfo.value already contains a relative path like 'etudiants.html?data=...'
            finalUrl = origin + '/' + urlInfo.value;
            console.log('Using inline payload, urlLen=', finalUrl.length);
        }

        shareZone.style.display = "block";
        qrContainer.innerHTML = "";
        try {
            new QRCode(qrContainer, {
                text: finalUrl,
                width: 250,
                height: 250,
                colorDark: "#003366",
                colorLight: "#ffffff",
                correctLevel: QRCode.CorrectLevel.L
            });
        } catch (error) {
            console.error('Erreur de génération : ', error);
            alert('Le contenu est encore trop lourd. Essayez de raccourcir vos questions.');
            return;
        }

        // persist active session id (local) for teacher UI
        localStorage.setItem('active_session_id', data.id);
        const shareLinkEl = document.getElementById('share-link');
        if (shareLinkEl) {
            shareLinkEl.href = finalUrl;
            shareLinkEl.textContent = finalUrl;
            shareLinkEl.setAttribute('rel','noopener');
        }
        if (truncated) alert('Session lancée (questions éventuellement tronquées pour tenir dans le QR).');
        else alert('Session lancée ! Partagez le QR Code.');
    })();
}

function prefillExample(){
    try{
        var set = function(id, val){ var el = document.getElementById(id); if(el) el.value = val; };
        set('course','Programmation 101');
        set('num','1');
        set('code','1234');
        set('close','12:00');
        set('q1',"Qu'est-ce qu'un algorithme ?");
        set('r1','Une procédure définie');
        set('q2','Quel langage utilise-t-on ici ?');
        set('r2','Python');
        set('q3','Que signifie CPU ?');
        set('r3','Unité centrale de traitement');
        console.log('Formulaire prérempli pour test.');
    }catch(e){console.error('prefillExample error',e);}
}

// Fonction pour rafraîchir le tableau des présences (à appeler via un setInterval par exemple)
function rafraichirTableau() {
    const rapports = JSON.parse(localStorage.getItem('rapport_final')) || [];
    const activeId = localStorage.getItem('active_session_id');
    const tbody = document.getElementById('tableBody');
    
    if(!tbody || !activeId) return;

    tbody.innerHTML = rapports
        .filter(r => r.sessionID == activeId)
        .map(r => `
            <tr style="color: ${r.statut === 'ABSENT' ? '#dc3545' : '#28a745'}">
                <td>${r.mail}</td>
                <td>${r.score}</td>
                <td><strong>${r.statut}</strong></td>
            </tr>
        `).join('');
}

// On rafraîchit le tableau toutes les 3 secondes pour voir les étudiants arriver
setInterval(rafraichirTableau, 3000);
