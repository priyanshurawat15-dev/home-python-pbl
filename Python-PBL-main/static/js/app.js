// static/js/app.js
async function uploadCSV(){
  const f = document.getElementById('csvFile').files[0];
  if(!f){ alert('Select a CSV file'); return; }
  const fd = new FormData(); fd.append('file', f);
  const res = await fetch('/api/upload_timetable', { method:'POST', body: fd });
  const j = await res.json();
  document.getElementById('adminResp').innerText = JSON.stringify(j, null, 2);
}

// helper to create a single room card (Bootstrap)
function makeRoomCard(room) {
  // room: { code, capacity, location }
  const col = document.createElement('div');
  col.className = 'col-md-4';

  const card = document.createElement('div');
  card.className = 'card h-100';

  const body = document.createElement('div');
  body.className = 'card-body d-flex flex-column';

  const title = document.createElement('h5');
  title.className = 'card-title';
  title.innerText = room.code;

  const cap = document.createElement('p');
  cap.className = 'card-text mb-1';
  cap.innerHTML = `<strong>Capacity:</strong> ${room.capacity || 'N/A'}`;

  const loc = document.createElement('p');
  loc.className = 'card-text text-muted mt-auto';
  loc.innerHTML = `<small>${room.location || 'Location not specified'}</small>`;

  body.appendChild(title);
  body.appendChild(cap);
  body.appendChild(loc);

  card.appendChild(body);
  col.appendChild(card);
  return col;
}

async function searchRooms(){
  const data = {
    week_day: parseInt(document.getElementById('week').value),
    start_time: document.getElementById('start').value,
    end_time: document.getElementById('end').value,
    room_type: document.getElementById('type').value,
    capacity: parseInt(document.getElementById('cap').value || 0)
  };

  // show loading state
  const container = document.getElementById('searchResults');
  container.innerHTML = '<div class="col-12"><div class="alert alert-info mb-0">Searching for free rooms…</div></div>';

  try {
    const res = await fetch('/api/search_rooms', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify(data)
    });
    const json = await res.json();

    // clear
    container.innerHTML = '';

    const rooms = json.free_rooms || [];
    if(rooms.length === 0){
      container.innerHTML = '<div class="col-12"><div class="alert alert-warning">No free rooms found for the selected slot.</div></div>';
      return;
    }

    // create cards
    rooms.forEach(r => {
      const cardCol = makeRoomCard(r);
      container.appendChild(cardCol);
    });

  } catch(err){
    container.innerHTML = `<div class="col-12"><div class="alert alert-danger">Error searching rooms: ${err.message}</div></div>`;
  }
}


async function checkTeacher(){
  const email = document.getElementById('temail').value;
  const params = new URLSearchParams({
    email, week_day: document.getElementById('tweek').value,
    start_time: document.getElementById('tstart').value, end_time: document.getElementById('tend').value
  });
  const res = await fetch('/api/teacher_availability?' + params.toString());
  const j = await res.json();
  document.getElementById('teacherResp').innerText = JSON.stringify(j, null, 2);
}

// attach handlers (safe even if run before DOM)
document.addEventListener('DOMContentLoaded', () => {
  const up = document.getElementById('uploadBtn'); if(up) up.onclick = uploadCSV;
  const sb = document.getElementById('searchBtn'); if(sb) sb.onclick = searchRooms;
  const tb = document.getElementById('teacherBtn'); if(tb) tb.onclick = checkTeacher;
});
