x = 10:10:200;
my = [179.03,127.66,106.63,97.61,92.63,89.39,86.76,85.70,84.51,82.73,82.20,82.02,80.79,80.53,80.24,80.00,79.37,79.34,78.32,78.09];
% my = [174.69,124.34,104.16,96.33,91.66,89.08,87.11,86.47,85.98,84.48,84.34,84.39,83.25,83.60,83.54,83.52,82.85,83.32,82.77,82.60];
krum = [202.5505, 142.2239, 118.1968, 106.8662, 100.2426, 96.1628, 93.1816, 90.8034, 88.9621, 88.6368, 88.0694, 86.8748, 85.9868, 85.6989, 84.5389, 84.9885, 84.7705, 83.5344, 83.5555, 82.8465];
user = [1973.164, 1456.913, 1012.004, 792.7666, 663.5704, 548.6065, 422.5497, 334.9541, 274.1423, 227.8235, 205.3229, 196.646, 182.7379, 172.7134, 158.8387, 150.4756, 141.2199, 130.9659, 126.7336, 122.5795];
avg = [201.9, 142.1, 117.9, 106.2, 99.37, 95.67, 92.42, 90.11, 88.23, 87.45, 86.92, 85.53, 84.4, 83.91, 82.64, 82.53, 82.37, 81.48, 81.27, 80.62];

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

legend('Location', 'northwest', 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Training Loss', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([73, 177.2]); % Set the axis limits.
yticks(80:20:160); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/80_nonatt_train_ct.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
