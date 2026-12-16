x = 10:10:200;
%lmy = [78.7896, 78.5806, 78.6141, 78.6722, 78.4854, 78.3016, 78.5766, 78.4591, 78.2965, 78.3299, 78.1892, 78.0571, 78.2055, 78.1356, 78.1827, 78.4847, 78.0623, 77.98, 78.101, 78.1291] ;
lmy = [77.67,77.75,77.49,77.59,77.47,77.36,77.24,77.37,77.38,77.50,77.48,77.39,77.39,77.31,77.31,77.41,77.27,77.25,77.12,77.02];
lkrum = [84.0182, 83.805, 83.7976, 83.6537, 83.7129, 83.7054, 83.7449, 83.8921, 83.6695, 83.6101, 83.4868, 83.4557, 83.4581, 83.3173, 83.2927, 83.3011, 83.2755, 83.3875, 83.4222, 83.7772] ;
luser = [2267.92, 2316.29, 2219.7, 2305.77, 2280.73, 2323.22, 2364.6, 2456.9, 2464.08, 2440.18, 2272.81, 2246.51, 2323.81, 2290.9, 2442.89, 2335.85, 2354.52, 2324.55, 2305.41, 2352.11] ;
lavg = [413.995, 430.243, 417.084, 423.497, 412.194, 413.717, 377.217, 406.438, 403.633, 408.047, 389.763, 379.686, 400.661, 386.786, 401.196, 394.9, 388.413, 384.159, 400.809, 413.596] ;
%my = [189.626, 127.731, 105.46, 95.4426, 91.1471, 88.7837, 87.1222, 85.145, 83.9235, 82.8732, 81.639, 80.8473, 80.63, 80.1047, 79.9962, 79.6627, 78.9854, 78.9213, 78.3299, 78.1291] ;
my = [179.00,124.44,104.73,95.61,90.22,87.70,85.15,84.03,82.93,82.16,81.48,80.28,79.46,79.10,78.67,78.05,77.62,77.67,77.48,77.02];
krum = [208.523, 144.912, 121.226, 108.463, 101.472, 97.0931, 93.2459, 91.1865, 89.4895, 88.2137, 87.6036, 86.9064, 85.9803, 85.3733, 84.811, 84.4554, 84.2877, 83.9284, 83.6101, 83.7772] ;
user = [2460.26, 2191.03, 2241.16, 2251.82, 2440.92, 2248.22, 2181.73, 2295.73, 2326.4, 2244.72, 2200.32, 2003.86, 2139.25, 2283.56, 2320.52, 2116.79, 2035.37, 2233.85, 2440.18, 2352.11] ;
avg = [484.89, 449.561, 420.305, 432.426, 419.453, 379.952, 351.087, 385.255, 396.225, 394.563, 418.57, 412.136, 399.984, 429.746, 425.136, 464.354, 419.295, 413.589, 408.047, 413.596] ;



mc = [62, 107, 7] / 255;
kc = [237, 177, 32] / 255;
uc = [126, 47, 142] / 255;
ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'BIT-FL');
hold on; % Keep the current plot to add more lines.
plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');

legend( 'FontWeight', 'bold',Location=[0.72,0.53,0.1,0.1]);

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Loss', 'FontWeight', 'bold');
xlim([0, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0, 2850]); % Set the axis limits.
yticks(0:500:2500); % Set the tick positions.

positionB = [0.606, 0.33, 0.28, 0.14]; % [left, bottom, width, height]
% Create figure B.
axesB = axes('Position', positionB);

% Draw the desired plot in figure B.
x2 = 181:1:200;
plot(axesB, x2, lmy, '-', 'Color', mc, 'LineWidth', 1.5);
hold on; % Keep the current plot to add more elements.
plot(axesB, x2, lkrum, '-.', 'Color', kc, 'LineWidth', 1.5);
plot(axesB, x2, lavg, '--', 'Color', ac, 'LineWidth', 1.5);

xlim([180.5, 201]); % Set the axis limits.
xticks(180:5:201); % Set the tick positions.
ylim([73, 87]); % Set the axis limits.
yticks(75:5:90); % Set the tick positions.
set(gca, 'FontSize', 10, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
% exportgraphics(gcf, './image/80_ratt_test_ct.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;