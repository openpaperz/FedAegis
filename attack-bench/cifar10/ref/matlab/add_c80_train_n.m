x = 10:10:200;
my = [179.03,127.66,106.63,97.61,92.63,89.39,86.76,85.70,84.51,82.73,82.20,82.02,80.79,80.53,80.24,80.00,79.37,79.34,78.32,78.09];
% my = [174.69,124.34,104.16,96.33,91.66,89.08,87.11,86.47,85.98,84.48,84.34,84.39,83.25,83.60,83.54,83.52,82.85,83.32,82.77,82.60];
krum = [ 192.256,139.325,119.277,109.262,103.358,98.710,96.216,94.915,93.460,92.272,92.497,92.794,93.332,92.056,92.649,92.698,91.897,91.018,90.870,90.975 ];
user = [1973.164, 1456.913, 1012.004, 792.7666, 663.5704, 548.6065, 422.5497, 334.9541, 274.1423, 227.8235, 205.3229, 196.646, 182.7379, 172.7134, 158.8387, 150.4756, 141.2199, 130.9659, 126.7336, 122.5795];
avg = [ 192.228,139.861,117.561,106.279,99.857,95.923,92.376,91.067,89.693,87.797,87.590,87.400,86.075,85.812,85.505,84.425,83.773,83.726,82.571,82.476 ];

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
ylim([73, 199.2]); % Set the axis limits.
yticks(80:20:180); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/add_80_nonatt_train_ct.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
