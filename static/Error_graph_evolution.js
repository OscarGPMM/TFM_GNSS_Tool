google.charts.load('current', {'packages':['corechart']});
google.charts.setOnLoadCallback(setupPage_e);

function loadData_e(callback) {
    $.get("/api/data/error_evolution")
        .done(callback)
        .fail(function(error) {
            console.error("Error loading data:", error);
            // Handle the error appropriately, e.g., show an error message to the user.
        });
}

function drawChart_e() {
    loadData_e(function(data){
        let data_array = JSON.parse(data);
        // Update title and axis labels
        let options = {
            title: 'Error vs Tiempo',
            backgroundColor: '#131C2E',
            titleTextStyle: { color: '#E7ECF3' },
            hAxis: {title: 'Tiempo', textStyle: { color: '#E7ECF3' }, titleTextStyle: { color: '#E7ECF3' }, gridlines: { color: '#28344A' }},
            vAxis: {title: 'Error (m)', textStyle: { color: '#E7ECF3' }, titleTextStyle: { color: '#E7ECF3' }, gridlines: { color: '#28344A' }},
            legend: { textStyle: { color: '#E7ECF3' } },
            width: 1200,
            height: 600
        };
        
        
       /* function secondsToUTC(s){
            // Calculate milliseconds in a year
            const minute = 1000 * 60;
            const hour = minute * 60;
            const day = hour * 24;
            const year = day * 365.25;
  
            // Divide Time with a year
            let years = Math.round(s / year);
            s = s - years*year;
            let days = Math.round(s / day);
            s = s - days*day;
            let hours = Math.round(s / hour);
            s = s - hours*hour;
            let minutos = Math.round(s / minute);
            s = s - minutos*minute
            
            return [hours + 5, minutos + 15, s] 
            }
            
            for (let i = 0; i < data_array.length; i++){
                data_array[i][0] = secondsToUTC(data_array[i][0])
            }
            */
        // Concatenate header and data arrays
        let data_array_with_headers = [['Tiempo','Error UTM (2D)', 'Error cartesiano (3D)']].concat(data_array);
        console.log(data_array_with_headers);

        // Create data table
        let dataTable = google.visualization.arrayToDataTable(data_array_with_headers);

        // Create ScatterChart
        let chart = new google.visualization.LineChart(document.getElementById('chart_div_e'));

        // Draw chart
        chart.draw(dataTable, options);

    });
}

function setupPage_e(){
    loadData_e(drawChart_e);
    setTimeout(setupPage_e, 2000);
}