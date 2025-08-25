'''
@app.route('/book_ticket', methods=['GET', 'POST'])
def book_ticket():
    # Get distinct cities for dropdown
    city_query = text("SELECT DISTINCT city FROM Station")
    result = db.session.execute(city_query)
    cities = [row.city for row in result]

    trains = []

    if request.method == 'POST':
        # Case 1: The user selected source and destination
        if 'source' in request.form and 'destination' in request.form:
            source = request.form['source']
            destination = request.form['destination']

            if source != destination:
                query = text("""
                    SELECT 
                        T.train_id, 
                        T.name AS train_name,
                        T.image,
                        GROUP_CONCAT(S.city ORDER BY R.arrival_time SEPARATOR ' -> ') AS route
                    FROM 
                        reaches R
                    JOIN 
                        train T ON R.train_id = T.train_id
                    JOIN 
                        station S ON R.station_no = S.station_no
                    GROUP BY 
                        T.train_id, T.name, T.image
                    HAVING 
                        route LIKE :src_pattern AND route LIKE :dst_pattern
                    ORDER BY 
                        T.train_id;
                """)

                result = db.session.execute(query, {
                    'src_pattern': f"%{source}%",
                    'dst_pattern': f"%{destination}%"
                }).fetchall()

                for row in result:
                    trains.append({
                        "train_id": row[0],
                        "train_name": row[1],
                        "image": row[2],
                        "route": row[3]
                    })

        # Case 2: The user clicked a "Select Train" button
        elif 'train_id' in request.form:
            train_id = request.form['train_id']
            session['selected_train_id'] = train_id
            return redirect(url_for('book_ticket2'))

    return render_template("book_ticket.html", cities=cities, trains=trains)
'''