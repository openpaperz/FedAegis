x = 10:10:200;
% my = [188.0032, 133.9588, 117.2274, 104.763, 100.6654, 94.5547, 96.0342, 95.875, 94.0759, 95.9601, 93.886, 91.7862, 92.6918, 91.869, 93.825, 93.9433, 91.448, 92.1398, 92.7791, 90.9714];
my = [177.64,127.82,110.56,103.16,98.60,95.27,95.43,94.45,93.62,91.11,91.95,90.21,90.20,88.76,90.71,91.09,88.91,88.01,87.41,86.72];
krum = [203.2733, 145.16, 122.915, 109.7412, 104.6868, 95.8362, 96.9049, 95.9448, 94.0567, 93.521, 92.0787, 92.1425, 91.5274, 90.6755, 92.1973, 92.1384, 91.1446, 90.9969, 89.5422, 88.7773];
user = [1975.582, 1504.817, 1021.487, 739.9378, 590.1353, 438.8023, 360.2274, 292.9727, 233.9433, 222.3737, 188.1829, 170.945, 157.4265, 153.7322, 145.0266, 135.1756, 126.4235, 123.8068, 117.3966, 116.7518];
avg = [202.9, 144.8, 120.4, 106.8, 101.8, 93.41, 94.05, 92.82, 91.03, 90.72, 89.32, 88.81, 87.66, 87.17, 88.06, 87.28, 85.78, 85.71, 84.64, 83.74];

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

% legend('Location', 'Best', 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

legend('Position', [0.73 0.77 0.1 0.1], 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Training Loss', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([79.8, 170.2]); % Set the axis limits.
yticks(80:20:160); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/40_nonatt_train_ct.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
