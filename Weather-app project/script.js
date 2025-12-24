const API_KEY = '28a295c41408348fe81491ffc125b1ce';

const weatherIcons = {
    'Clear': '<i class="fas fa-sun" style="color: #ffc107;"></i>',
    'Clouds': '<i class="fas fa-cloud" style="color: #9e9e9e;"></i>',
    'Rain': '<i class="fas fa-cloud-rain" style="color: #2196f3;"></i>',
    'Drizzle': '<i class="fas fa-cloud-rain" style="color: #90caf9;"></i>',
    'Thunderstorm': '<i class="fas fa-bolt" style="color: #ffeb3b;"></i>',
    'Snow': '<i class="fas fa-snowflake" style="color: #bbdefb;"></i>',
    'Mist': '<i class="fas fa-smog" style="color: #bdbdbd;"></i>',
    'Smoke': '<i class="fas fa-smog" style="color: #9e9e9e;"></i>',
    'Haze': '<i class="fas fa-smog" style="color: #bcaaa4;"></i>',
    'Dust': '<i class="fas fa-smog" style="color: #a1887f;"></i>',
    'Fog': '<i class="fas fa-smog" style="color: #bdbdbd;"></i>',
    'Sand': '<i class="fas fa-smog" style="color: #d7ccc8;"></i>',
    'Ash': '<i class="fas fa-smog" style="color: #757575;"></i>',
    'Squall': '<i class="fas fa-wind" style="color: #64b5f6;"></i>',
    'Tornado': '<i class="fas fa-tornado" style="color: #616161;"></i>'
};

function getWeatherIcon(weatherMain) {
    return weatherIcons[weatherMain] || '<i class="fas fa-cloud" style="color: #666;"></i>';
}

async function getWeather() {
    const city = document.getElementById("city").value.trim();
    const resultDiv = document.getElementById("result");
    const errorDiv = document.getElementById("error");
    const loadingDiv = document.getElementById("loading");

    if (!city) {
        errorDiv.textContent = "Please enter a city name.";
        errorDiv.classList.add("active");
        resultDiv.innerHTML = '';
        return;
    }

    errorDiv.classList.remove("active");
    loadingDiv.classList.add("active");
    resultDiv.innerHTML = '';

    const url = `https://api.openweathermap.org/data/2.5/weather?q=${city}&appid=${API_KEY}&units=metric`;

    try {
        const response = await fetch(url);
        
        if (!response.ok) {
            throw new Error("City not found. Please check the spelling and try again.");
        }

        const data = await response.json();
        loadingDiv.classList.remove("active");
        displayWeather(data);
    } catch (error) {
        loadingDiv.classList.remove("active");
        errorDiv.textContent = error.message;
        errorDiv.classList.add("active");
        resultDiv.innerHTML = '';
    }
}

function displayWeather(data) {
    const resultDiv = document.getElementById("result");
    const weather = data.weather[0];
    const main = data.main;
    const wind = data.wind;

    const weatherIcon = getWeatherIcon(weather.main);
    const feelsLike = (main.feels_like).toFixed(1);
    const tempMin = (main.temp_min).toFixed(1);
    const tempMax = (main.temp_max).toFixed(1);

    resultDiv.innerHTML = `
        <div class="weather-card">
            <h3><i class="fas fa-map-marker-alt" style="color: #00d4ff;"></i> ${data.name}, ${data.sys.country}</h3>
            
            <div class="weather-main">
                <div>
                    <div class="temperature">${(main.temp).toFixed(1)}°C</div>
                    <p style="color: #666; font-size: 1.1em; margin-top: 8px;">${weather.description.charAt(0).toUpperCase() + weather.description.slice(1)}</p>
                </div>
                <div class="weather-icon">${weatherIcon}</div>
            </div>

            <div class="weather-details">
                <div class="detail-item">
                    <p>Feels Like</p>
                    <strong>${feelsLike}°C</strong>
                </div>
                <div class="detail-item">
                    <p>Humidity</p>
                    <strong>${main.humidity}%</strong>
                </div>
                <div class="detail-item">
                    <p>Wind Speed</p>
                    <strong>${wind.speed} m/s</strong>
                </div>
                <div class="detail-item">
                    <p>Pressure</p>
                    <strong>${main.pressure} hPa</strong>
                </div>
                <div class="detail-item">
                    <p>Min Temperature</p>
                    <strong>${tempMin}°C</strong>
                </div>
                <div class="detail-item">
                    <p>Max Temperature</p>
                    <strong>${tempMax}°C</strong>
                </div>
            </div>
        </div>
    `;
}

document.getElementById("city").addEventListener("keypress", function(event) {
    if (event.key === "Enter") {
        getWeather();
    }
});
