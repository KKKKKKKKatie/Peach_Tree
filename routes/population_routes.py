from flask import request, render_template_string
from config import page_wrapper
from db import query_all, exec_write, query_one


def register_population_routes(app):
    @app.route("/population", methods=["GET", "POST"])
    def population_form():
        """
        Page for updating a city's population.
        City dropdown dynamically filters based on selected state.
        """
        message = ""
        old_pop_val = None
        new_pop_val = None

        if request.method == "POST":
            state = request.form.get("state", "").strip()
            city = request.form.get("city", "").strip()
            new_pop_str = request.form.get("new_population", "").strip()

            try:
                new_pop_val = int(new_pop_str)
                if new_pop_val < 0:
                    raise ValueError()
            except ValueError:
                message = "ERROR: Population must be a positive number."
            else:
                result = query_one(
                    "SELECT Population FROM City WHERE Name = %s AND State = %s;",
                    (city, state),
                )
                old_pop_val = result["Population"] if result else None

                exec_write(
                    """
                    UPDATE City
                    SET Population = %s
                    WHERE Name = %s AND State = %s;
                    """,
                    (new_pop_val, city, state),
                )
                message = (
                    f"Population updated successfully. "
                    f"Population changed from {old_pop_val:,} to {new_pop_val:,}."
                    if old_pop_val is not None
                    else "Population updated successfully."
                )

        # Fetch all states and cities
        states = query_all("SELECT DISTINCT State FROM City ORDER BY State;")
        cities = query_all("SELECT Name, State FROM City ORDER BY State, Name;")

        # Convert to JS-friendly dict
        city_dict = {}
        for c in cities:
            st = c["State"]
            if st not in city_dict:
                city_dict[st] = []
            city_dict[st].append(c["Name"])

        # Build HTML
        body = f"""
        <div class="box">
            <h2>Update City Population</h2>
            <p style="color: green;">{message}</p>
            <form method="POST" class="inline-form">
                <label>State:
                    <select id="state" name="state" required>
                        <option value="">-- Select State --</option>
                        {''.join([f"<option value='{s['State']}'>{s['State']}</option>" for s in states])}
                    </select>
                </label>

                <label>City:
                    <select id="city" name="city" required disabled>
                        <option value="">-- Select City --</option>
                    </select>
                </label>

                <label>New Population:
                    <input name="new_population" type="number" min="0" required />
                </label>

                <button class="btn" type="submit">Save</button>
                <a class="btn" href="/">Back</a>
            </form>
        </div>

        <script>
            // JavaScript: dynamically populate city dropdown
            const cityData = {city_dict};  // Python dict -> JS object
            const stateSelect = document.getElementById('state');
            const citySelect = document.getElementById('city');

            stateSelect.addEventListener('change', () => {{
                const state = stateSelect.value;
                citySelect.innerHTML = '<option value="">-- Select City --</option>';
                if (state && cityData[state]) {{
                    cityData[state].forEach(city => {{
                        const opt = document.createElement('option');
                        opt.value = city;
                        opt.textContent = city;
                        citySelect.appendChild(opt);
                    }});
                    citySelect.disabled = false;
                }} else {{
                    citySelect.disabled = true;
                }}
            }});
        </script>
        """

        return render_template_string(page_wrapper("Population Form", body))
